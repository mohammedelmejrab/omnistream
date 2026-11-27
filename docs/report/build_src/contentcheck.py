"""Check every results table in the report against the raw result files."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_content as fc

B = r"C:/Users/mehme/omnistream-integrated/docs/eval/bench"
issues = []
def chk(label, got, exp, tol=0.051):
    try:
        g = float(str(got).replace("**", "").replace(",", ""))
    except ValueError:
        issues.append(f"{label}: cannot parse {got!r}"); return
    if abs(g - exp) > tol:
        issues.append(f"{label}: report {g} vs source {exp:.3f}")

tables = {it[1]: it for it in fc.MAIN + fc.APPC if it[0] == "table"}
def rows(key): return tables[key][5]
def clean(s): return s.replace("**", "")
def pair(s):
    a, b = clean(s).split("/")[:2]
    return float(a), float(b)

QA = {"musique": "qa-musique-n200-s0-20261120T030025Z.json", "2wiki": "qa-2wiki-n200-s0-20261120T015047Z.json",
      "hotpotqa": "qa-hotpotqa-n200-s0-20261120T072832Z.json"}
agg = {ds: json.load(open(os.path.join(B, f)))["aggregates"] for ds, f in QA.items()}
DS = ["musique", "2wiki", "hotpotqa"]

# Table t4 (QA EM/F1): our rows
m = {"Closed book, no retrieval (ours)": "closed_book", "External, LlamaIndex (ours)": "external",
     "Own retrieval, single-step (ours)": "own", "Own retrieval + subagents, multi-step (ours)": "own+subagents"}
for r in rows("t4"):
    k = clean(r[0])
    if k in m:
        for i, ds in enumerate(DS):
            em, f1 = pair(r[i + 1]); a = agg[ds][m[k]]
            chk(f"t4 {k} {ds} EM", em, 100 * a["exact_match"]["mean"]); chk(f"t4 {k} {ds} F1", f1, 100 * a["token_f1"]["mean"])
# Table t2: own and external R@2/R@5 from QA runs
for r in rows("t2"):
    k = clean(r[0])
    cfg = "own" if k.startswith("Own") else "external" if k.startswith("External") else None
    if cfg:
        for i, ds in enumerate(DS):
            r2, r5 = pair(r[i + 1]); a = agg[ds][cfg]
            chk(f"t2 {k} {ds} R@2", r2, 100 * a["recall_at_2"]["mean"]); chk(f"t2 {k} {ds} R@5", r5, 100 * a["recall_at_5"]["mean"])
# AR (single-step) from test-retrieval final; IRCoT from ircot json
fin = {ds: json.load(open(os.path.join(B, "test-retrieval", f"{ds}-final.json")))["summary"] for ds in DS}
irc = {ds: json.load(open(os.path.join(B, "test-retrieval", f"{ds}-ircot.json")))["summary"] for ds in DS}
for r in rows("tar"):
    k = clean(r[0]); src = fin if k.startswith("Own") else irc if k.startswith("IRCoT") else None
    if src:
        for i, ds in enumerate(DS):
            a2, a5 = pair(r[i + 1]); chk(f"tar {k} {ds} AR@2", a2, src[ds]["AR@2"]); chk(f"tar {k} {ds} AR@5", a5, src[ds]["AR@5"])
for r in rows("t3"):
    if clean(r[0]).startswith("IRCoT + own"):
        for i, ds in enumerate(DS):
            a2, a5 = pair(r[i + 1]); chk(f"t3 {ds} R@2", a2, irc[ds]["R@2"]); chk(f"t3 {ds} R@5", a5, irc[ds]["R@5"])
for r in rows("c2"):
    ds = {"MuSiQue": "musique", "2Wiki": "2wiki", "HotpotQA": "hotpotqa"}[r[0]]
    for j, key in enumerate(["R@2", "R@5", "AR@2", "AR@5"]):
        chk(f"c2 {ds} {key}", r[j + 1], irc[ds][key])
    j = json.load(open(os.path.join(B, "test-retrieval", f"{ds}-ircot.json")))
    chk(f"c2 {ds} s/q", r[6], j.get("seconds_per_question", -1), 0.051)
    chk(f"c2 {ds} steps", r[5], j.get("ircot_steps", -1), 0.5)
# C.1 full final table
cmap = {"Closed book": "closed_book", "External": "external", "Own": "own", "Own + subagents": "own+subagents"}
dsmap = {"MuSiQue": "musique", "2Wiki": "2wiki", "HotpotQA": "hotpotqa"}
for r in rows("c1"):
    ds, cfg = dsmap[r[0]], cmap[r[1]]; a = agg[ds][cfg]
    for col, key in ((2, "exact_match"), (3, "token_f1")):
        mean, lo, hi = [float(x) for x in re.findall(r"[\d.]+", r[col])]
        chk(f"c1 {ds} {cfg} {key}", mean, 100 * a[key]["mean"]); chk(f"c1 {ds} {cfg} {key} lo", lo, 100 * a[key]["ci_low"]); chk(f"c1 {ds} {cfg} {key} hi", hi, 100 * a[key]["ci_high"])
    for col, key in ((4, "recall_at_2"), (5, "recall_at_5")):
        if r[col] != "-": chk(f"c1 {ds} {cfg} {key}", r[col], 100 * a[key]["mean"])
    chk(f"c1 {ds} {cfg} latency", r[6], a["mean_latency_seconds"], 0.051)
    chk(f"c1 {ds} {cfg} cost", r[7], a["total_cost_usd"], 0.0006)
# Dev table
tagmap = {"Passage nodes (setting of the first test run)": "pr-off", "+ cross-encoder ranking of the passage pool": "pr-ce",
          "+ fused PageRank and cross-encoder ranks": "pr-rrf", "Fusion + 50 dense passages (instead of 20)": "rrf-dk50",
          "Fusion + question decomposition": "rrf-decomp", "Fusion + re-seeding (second walk)": "rrf-reseed",
          "... + PageRank damping 0.5": "rs-d05", "... + PageRank weight 3 in the fusion": "rs-w3",
          "... + fact seeds (top 3 reranked facts)": "fs3", "... + fact seeds + PageRank weight 2 (final)": "fs3w2"}
for r in rows("dev"):
    k = clean(r[0])
    if k not in tagmap:
        print("dev row not mapped:", k); continue
    for i, ds in enumerate(DS):
        cell = clean(r[i + 1])
        f = os.path.join(B, "dev", f"{ds}-{tagmap[k]}.json")
        if not cell:
            continue
        if not os.path.exists(f):
            issues.append(f"dev {k} {ds}: no source file {os.path.basename(f)}"); continue
        s = json.load(open(f))["summary"]; a, b = pair(cell)
        chk(f"dev {k} {ds} R@2", a, s["R@2"]); chk(f"dev {k} {ds} R@5", b, s["R@5"])
ew = [json.load(open(os.path.join(B, "dev", f"2wiki-ew{p}.json")))["summary"] for p in (2, 4, 8)]
print("edge-weight variants 2wiki:", [(e["R@2"], e["R@5"]) for e in ew])
print("hop 2wiki:", json.load(open(os.path.join(B, "dev", "2wiki-hop.json")))["summary"])
print("\n".join(issues) if issues else "ALL CHECKED VALUES MATCH")
