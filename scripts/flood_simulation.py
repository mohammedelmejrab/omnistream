"""Flood simulation for success criterion SC-4 (no network, no LLM calls).

A source floods the intake with far more than 20 updates in one 60-second window.
The intake (spec C2) must stop every redundant payload before it reaches the job
queue, i.e. before any language-model cost. Scenarios:

  A  exact replays: one article re-sent 300 times, all at once (concurrent)
  B  disguised replays: tracking parameters, trailing slash, case and spacing changes
  C  mixed flood: 20 new articles hidden among 400 replays of them, shuffled
  D  modified copies: 100 copies that each change one word (not redundant by hash);
     the per-source hourly cap must bound how many reach the queue

    python scripts/flood_simulation.py   -> docs/eval/flood_simulation.json
"""

from __future__ import annotations

import asyncio
import json
import random
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from omnistream.db import Repository
from omnistream.ingest.intake import Intake
from omnistream.models import RawItem, Source

ROOT = Path(__file__).resolve().parents[1]
PUB = datetime(2026, 11, 20, tzinfo=UTC)
BODY = (
    "Acme Corp said on Thursday that its board appointed Jane Doe as chief executive, "
    "replacing John Roe, who will remain an adviser until the end of the year. "
) * 3


def source(sid: str, cap: int = 30) -> Source:
    return Source(
        id=sid, type="rss", url=f"https://{sid}.test/feed.xml", max_items_per_hour=cap
    )


def item(sid: str, url: str, text: str) -> RawItem:
    return RawItem(
        source_id=sid, url=url, title="Acme names new CEO", text=text, published_at=PUB
    )


async def run_batch(
    intake: Intake, src: Source, items: list[RawItem], concurrent: bool
) -> list:
    if concurrent:
        return await asyncio.gather(
            *(intake.accept(i, src, b"raw", "html") for i in items)
        )
    return [await intake.accept(i, src, b"raw", "html") for i in items]


def disguise(url: str, text: str, k: int) -> tuple[str, str]:
    variants = [
        (url + "?utm_source=x&utm_campaign=flood", text),
        (url + "/", text),
        (url + "?fbclid=abc" + str(k), text),
        (url.replace("https://", "HTTPS://").replace(".test", ".TEST"), text),
        (url, text.upper()),
        (url, "  " + text.replace(" ", "   ") + "\n\n"),
        (url + "?ref=feed", "\t" + text.replace(". ", ".\n")),
    ]
    return variants[k % len(variants)]


async def main() -> dict:
    rng = random.Random(7)
    results = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo = Repository.from_path(str(Path(tmp) / "state.db"))
        intake = Intake(repo, tmp)

        # A: exact replays, concurrent
        s = source("a")
        await repo.upsert_source(s)
        first = item("a", "https://a.test/acme-ceo", BODY)
        t0 = time.perf_counter()
        out = await run_batch(intake, s, [first] * 301, concurrent=True)
        queued = sum(r is not None for r in out)
        results["A_exact_replays"] = {
            "sent": 301,
            "new": 1,
            "queued": queued,
            "redundant_blocked": 301 - queued,
            "redundant": 300,
            "seconds": round(time.perf_counter() - t0, 2),
        }

        # B: disguised replays of an already-accepted article
        s = source("b")
        await repo.upsert_source(s)
        base = item("b", "https://b.test/acme-ceo", BODY)
        await run_batch(intake, s, [base], concurrent=False)
        copies = [item("b", *disguise(base.url, BODY, k)) for k in range(140)]
        out = await run_batch(intake, s, copies, concurrent=True)
        queued = sum(r is not None for r in out)
        results["B_disguised_replays"] = {
            "sent": 140,
            "redundant": 140,
            "queued": queued,
            "redundant_blocked": 140 - queued,
            "variants": 7,
        }

        # C: 20 new articles hidden among 400 replays, shuffled, concurrent
        s = source("c")
        await repo.upsert_source(s)
        fresh = [
            item("c", f"https://c.test/story-{n}", f"{BODY} Story number {n}.")
            for n in range(20)
        ]
        flood = fresh + [rng.choice(fresh) for _ in range(400)]
        rng.shuffle(flood)
        out = await run_batch(intake, s, flood, concurrent=True)
        queued_ids = {r.url for r in out if r is not None}
        results["C_mixed_flood"] = {
            "sent": 420,
            "new": 20,
            "redundant": 400,
            "new_queued": len(queued_ids & {f.url for f in fresh}),
            "queued": len([r for r in out if r is not None]),
            "redundant_blocked": 420 - len([r for r in out if r is not None]),
        }

        # D: modified copies (one changed word each), sequential; hourly cap 30
        s = source("d", cap=30)
        await repo.upsert_source(s)
        words = BODY.split()
        mods = []
        for n in range(100):
            w = list(words)
            w[n % len(w)] = w[n % len(w)] + "x"
            mods.append(item("d", f"https://d.test/acme-ceo-{n}", " ".join(w)))
        out = await run_batch(intake, s, mods, concurrent=False)
        queued = sum(r is not None for r in out)
        results["D_modified_copies"] = {
            "sent": 100,
            "hourly_cap": 30,
            "queued": queued,
            "held_back_by_cap": 100 - queued,
        }

        jobs = await repo.list_jobs()
        results["jobs_in_queue_total"] = len(jobs)
    redundant = sum(
        results[k]["redundant"]
        for k in ("A_exact_replays", "B_disguised_replays", "C_mixed_flood")
    )
    blocked = (
        results["A_exact_replays"]["redundant_blocked"]
        + results["B_disguised_replays"]["redundant_blocked"]
        + results["C_mixed_flood"]["redundant"]
        - (results["C_mixed_flood"]["queued"] - results["C_mixed_flood"]["new_queued"])
    )
    results["summary"] = {
        "redundant_payloads": redundant,
        "redundant_blocked": blocked,
        "interception_rate": round(blocked / redundant, 4),
        "new_articles_lost": 20
        - results["C_mixed_flood"]["new_queued"]
        + (1 - min(1, results["A_exact_replays"]["queued"])),
    }
    return results


if __name__ == "__main__":
    res = asyncio.run(main())
    dest = ROOT / "docs/eval/flood_simulation.json"
    dest.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
