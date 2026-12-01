"""Answer-latency check on DEVELOPMENT questions (never test questions).

Runs the full answer path (routing, retrieval, context, answer) for the own
configuration and records per-question wall time, LLM calls and cost, plus a
per-stage breakdown. Answers are scored too, so a speed change can be checked
for result-neutrality on the same questions.

    python scripts/dev_latency.py --dataset musique --n 20 [--subagents] [--tag name]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dev_retrieval import ROOT, dev_questions

from omnistream.config import Settings
from omnistream.db import Repository
from omnistream.eval.bench.metrics import exact_match, token_f1
from omnistream.eval.resources import UsageMeter, stage
from omnistream.retrieval.runtime import build_query_runtime


async def run(args) -> dict:
    snapshot_dir = ROOT / "data/snapshots" / f"bench-{args.dataset}-n200-full-oie"
    manifest = json.loads(
        (snapshot_dir / "bench_manifest.json").read_text(encoding="utf-8")
    )
    group = manifest["group_id"]
    _, questions, n_test = dev_questions(args.dataset, snapshot_dir, args.n, args.seed)
    settings = Settings().model_copy(update={"data_dir": str(snapshot_dir)})
    repo = Repository.from_path(str(snapshot_dir / "state.db"), settings=settings)
    runtime = build_query_runtime(settings, repo)
    rows = []
    with UsageMeter() as meter:
        try:
            for q in questions:
                stage.set(q.id)
                t0 = time.perf_counter()
                result = await runtime.answer(
                    q.question,
                    mode="own",
                    subagents=args.subagents,
                    answer_style="short",
                    pin=(group,),
                )
                elapsed = time.perf_counter() - t0
                usage = meter.summary().get(q.id) or {}
                answer = result.answer.text
                rows.append(
                    {
                        "id": q.id,
                        "seconds": round(elapsed, 2),
                        "answer": answer,
                        "em": exact_match(answer, list(q.answers)),
                        "f1": token_f1(answer, list(q.answers)),
                        "calls": usage.get("calls"),
                        "cost_usd": usage.get("cost_usd"),
                    }
                )
                print(f"{q.id} {elapsed:.1f}s calls={usage.get('calls')}", flush=True)
        finally:
            await runtime.close()
    secs = [r["seconds"] for r in rows]
    return {
        "dataset": args.dataset,
        "tag": args.tag,
        "n": len(rows),
        "seed": args.seed,
        "subagents": args.subagents,
        "excluded_test_questions": n_test,
        "mean_s": round(statistics.fmean(secs), 2),
        "median_s": round(statistics.median(secs), 2),
        "max_s": max(secs),
        "EM": round(100 * statistics.fmean(r["em"] for r in rows), 1),
        "F1": round(100 * statistics.fmean(r["f1"] for r in rows), 1),
        "calls": round(statistics.fmean((r["calls"] or 0) for r in rows), 1),
        "cost_usd": round(sum((r["cost_usd"] or 0) for r in rows), 4),
        "rows": rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--subagents", action="store_true")
    ap.add_argument("--tag", default="current")
    ap.add_argument(
        "--span-workers",
        type=int,
        default=None,
        help="1 = old sequential citation checks",
    )
    args = ap.parse_args()
    if args.span_workers is not None:
        from omnistream.retrieval import citations

        citations._SPAN_WORKERS = args.span_workers
    out = asyncio.run(run(args))
    dest = ROOT / "docs/eval/bench/latency" / f"{args.dataset}-{args.tag}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print({k: v for k, v in out.items() if k != "rows"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
