"""Held-out real-data test (T-13) result, run once (run 19 of snapshot real-v2-test)."""
def edit(path, pairs):
    s = open(path, encoding='utf8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a)); s = s.replace(a, b)
    open(path, 'w', encoding='utf8').write(s)

edit('sec56.py', [
 ('"Not run: building the test graph and answering the questions needs about 3 to 4 USD of language-model credit, more than the remaining credit (Section 7.1)", "Open"],',
  '"Run once with the final setting: 55 of 55 questions measured in all six configurations. Correctness (0 to 2): own retrieval + subagents 1.75, own retrieval 1.40, Graphiti search 1.07 (Section 6.1)", "Pass"],'),
 ('("p", "Detailed results with confidence intervals and latency, the development-set experiments and the earlier runs are given in Appendix C."),',
  '("p", "Finally, the held-out real-data test (T-13) checks the whole system on real news, finance filings and research abstracts that were never used during development. The test graph was built through the full ingestion pipeline (143 items: the gold items of the 55 test questions plus background items), and all six configurations answered the same 55 questions once, with the final setting ({T:realtest}). Answers are scored with the 0 to 2 correctness judge (Section 5.1.1); 95% confidence intervals are bootstrap intervals."),\n'
  '("table", "realtest", "Held-out real-data test, 55 questions: correctness (0 to 2) by question type and retrieval quality", [2350, 1600, 1000, 1000, 1000, 1000, 1688],\n'
  ' ["Configuration", "Correctness, all (95% CI)", "Single (15)", "Multi-hop (17)", "Time (13)", "Fresh (10)", "Recall@10 / citation faithfulness"],\n'
  ' [["External (LlamaIndex)", "1.18 [0.93, 1.44]", "1.87", "0.47", "1.08", "1.50", "0.70 / 0.84"],\n'
  '  ["Classic (text search)", "1.47 [1.24, 1.69]", "**2.00**", "0.65", "1.62", "1.90", "0.81 / 0.84"],\n'
  '  ["Graphiti search", "1.07 [0.80, 1.35]", "1.33", "0.47", "1.15", "1.60", "0.76 / 0.71"],\n'
  '  ["Own retrieval", "1.40 [1.16, 1.62]", "1.87", "0.59", "**1.77**", "1.60", "0.84 / 0.87"],\n'
  '  ["**Own retrieval + subagents**", "**1.75 [1.56, 1.91]**", "**2.00**", "**1.41**", "**1.77**", "1.90", "**0.88** / 0.89"],\n'
  '  ["Classic + subagents", "**1.75 [1.56, 1.89]**", "**2.00**", "**1.41**", "1.69", "**2.00**", "0.85 / **0.91**"]]),\n'
  '("p", "Own retrieval with subagents reached the best correctness (1.75 of 2), tied with classic text search with subagents (paired difference 0.00 [-0.16, +0.18]). Subagents improved our method significantly (+0.35 [+0.11, +0.60]), mainly on multi-hop questions (0.59 to 1.41). In single-step mode, our method was significantly better than Graphiti search (+0.33 [+0.05, +0.60]) and not significantly different from classic text search (-0.07 [-0.27, +0.15]). It had the best Recall@10 among the single-step configurations and the best score on time-sensitive questions. On this small real-data set the graph therefore helps mostly through better retrieval and time handling; the public benchmarks, with 200 questions each and fixed gold answers, remain the main evidence for answer quality."),\n'
  '("p", "Detailed results with confidence intervals and latency, the development-set experiments and the earlier runs are given in Appendix C."),'),
 ('"**Evaluation size.** The test sets have 200 questions per benchmark, and the held-out real-data split has not been run yet.",',
  '"**Evaluation size.** The test sets have 200 questions per benchmark, and the held-out real-data test has only 55 questions, so its confidence intervals are wide (about ±0.2 on the 0 to 2 scale).",'),
])

edit('content.py', [
 ('"Ahead of classic text search on the MuSiQue slice (F1 60.2 against 44.0) and on eval-v2; tied with classic + subagents on the small real-data development split."],',
  '"Ahead of classic text search on the MuSiQue slice (F1 60.2 against 44.0) and on eval-v2; on the held-out real-data test, tied with classic + subagents (1.75 each) and ahead of Graphiti search."],'),
 ('  ["Held-out real-data test (added)", "Not met", "Not run: the remaining language-model credit was not enough (Section 7.1)."],',
  '  ["Held-out real-data test (added)", "Met", "Run once with the final setting; best correctness 1.75 of 2 (own retrieval + subagents), see {T:realtest}."],'),
 ('[["Held-out real-data test (T-13, 55 questions)", "Run only once, after the final setting is frozen, so that its result cannot influence any choice. The setting was frozen only after the benchmark improvements, and by then the remaining language-model credit (about 2 USD) was below the 3 to 4 USD needed to build the test graph and answer the questions.", "Not run (budget)"],\n  ',
  '['),
 ('"**Larger and real-world evaluation.** Run the held-out real-data test, the full 1,000-question benchmarks,',
  '"**Larger and real-world evaluation.** Run a larger real-data test, the full 1,000-question benchmarks,'),
 ('so large imports finish in minutes instead of hours. This work is already in progress."',
  'so large imports finish in minutes instead of hours. A first step, batched graph writes, already makes graph writing about 42% faster with an identical graph."'),
])
print("ok")
