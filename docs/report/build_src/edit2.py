import re
p = 'content.py'
s = open(p, encoding='utf8').read()

def R(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b)

# --- dates out ---
R('"First test run (19 Nov): own retrieval against HippoRAG 1, single-step recall"', '"First test run: own retrieval against HippoRAG 1, single-step recall"')
R('"Final test run (20 Nov): all HippoRAG 1 tables (30 numbers)"', '"Final test run: all HippoRAG 1 tables (30 numbers)"')
R('"**First synthetic run (12 Nov).**', '"**First synthetic run.**')
R('"**First full test run (19 Nov).**', '"**First full test run.**')
R('("h3", "C.4 First full test run (19 Nov, earlier setting, not final)")', '("h3", "C.4 First full test run (earlier setting, not final)")')

# --- contributions ---
R('organised the team meetings.", "30%"]', 'organised the team meetings.", "27%"]')
R('completed the REST API and the Ask, Bubbles, Bubble detail, Settings and Eval pages (C6); built the evaluation harness, the data sets and the benchmark pipeline (C7);',
  "completed the REST API (C6); was responsible for the evaluation part together with Matin Rahimi and proposed running the full benchmark evaluation within the project's budget and hardware limits; built the evaluation harness, the data sets and the benchmark pipeline (C7);")
R('wrote Sections 5 to 9 of this report.", "27.5%"]', 'wrote Sections 5 to 9 of this report.", "29%"]')
R('built the ingestion endpoints, the Sources and Unsorted pages and the command-line tool;',
  'built the ingestion endpoints, the Sources and Unsorted pages and the command-line tool; worked on the user interface pages;')
R('wrote Sections 1 to 4 of this report.", "27.5%"]', 'wrote Sections 1 to 4 of this report.", "28%"]')
R('"Wrote the evaluation plan and a small development data set (10 items, 12 questions); built early versions',
  '"Shared responsibility for the evaluation part with Mohammed Ahmed G Elmejrab; wrote the evaluation plan and a small development data set (10 items, 12 questions); built early versions')
R('helped with the user interface.", "15%"]', 'helped with the user interface.", "16%"]')

# --- wider published-baseline tables ---
R('''[["**Own retrieval**", "**49.1 / 64.1**", "**72.0 / 90.4**", "**69.0 / 90.0**"],
  ["HippoRAG 1 (ColBERTv2) [13]", "40.9 / 51.9", "70.7 / 89.1", "60.5 / 77.7"],
  ["External (LlamaIndex, vector only)", "40.9 / 40.9", "64.4 / 64.4", "74.0 / 74.0"]]),''',
'''[["**Own retrieval (ours)**", "**49.1 / 64.1**", "**72.0 / 90.4**", "**69.0 / 90.0**"],
  ["External, LlamaIndex vector only (ours)", "40.9 / 40.9", "64.4 / 64.4", "74.0 / 74.0"],
  ["BM25 [20] (published)", "32.3 / 41.2", "51.8 / 61.9", "55.4 / 72.2"],
  ["Contriever [24] (published)", "34.8 / 46.6", "46.6 / 57.5", "57.2 / 75.5"],
  ["GTR (T5-base) [25] (published)", "37.4 / 49.1", "60.2 / 67.9", "59.4 / 73.3"],
  ["ColBERTv2 [15] (published)", "37.9 / 49.2", "59.2 / 68.2", "64.7 / 79.3"],
  ["RAPTOR [26] (published)", "35.7 / 45.3", "46.3 / 53.8", "58.1 / 71.2"],
  ["HippoRAG 1 (Contriever) [13] (published)", "41.0 / 52.1", "71.5 / 89.5", "59.0 / 76.2"],
  ["HippoRAG 1 (ColBERTv2) [13] (published)", "40.9 / 51.9", "70.7 / 89.1", "60.5 / 77.7"]]),''')
R('''[["**IRCoT + own retrieval**", "**54.2 / 73.2**", "**80.8 / 97.9**", "**75.0 / 94.8**"],
  ["IRCoT + HippoRAG 1 (ColBERTv2) [13]", "45.3 / 57.6", "75.8 / 93.9", "67.0 / 83.0"]]),''',
'''[["**IRCoT + own retrieval (ours)**", "**54.2 / 73.2**", "**80.8 / 97.9**", "**75.0 / 94.8**"],
  ["IRCoT + BM25 (published)", "34.2 / 44.7", "61.2 / 75.6", "65.6 / 79.0"],
  ["IRCoT + Contriever (published)", "39.1 / 52.2", "51.6 / 63.8", "65.9 / 81.6"],
  ["IRCoT + ColBERTv2 (published)", "41.7 / 53.7", "64.1 / 74.4", "67.9 / 82.0"],
  ["IRCoT + HippoRAG 1 (Contriever) (published)", "43.9 / 56.6", "75.3 / 93.4", "65.8 / 82.3"],
  ["IRCoT + HippoRAG 1 (ColBERTv2) (published)", "45.3 / 57.6", "75.8 / 93.9", "67.0 / 83.0"]]),''')
R('''[["Closed book (no retrieval)", "11.0 / 22.8", "38.5 / 42.2", "33.0 / 43.0"],
  ["External (LlamaIndex)", "19.0 / 25.3", "41.5 / 48.0", "50.5 / 62.5"],
  ["**Own retrieval (single-step)**", "**36.0 / 44.2**", "**60.5 / 68.1**", "**58.5 / 74.1**"],
  ["HippoRAG 1 (ColBERTv2) [13]", "19.2 / 29.8", "46.6 / 59.5", "41.8 / 55.0"],
  ["**Own retrieval + subagents (multi-step)**", "**38.0 / 49.0**", "**75.0 / 82.7**", "**65.0 / 79.8**"],
  ["IRCoT + HippoRAG 1 (ColBERTv2) [13]", "21.9 / 33.3", "47.7 / 62.7", "45.7 / 59.2"]]),''',
'''[["Closed book, no retrieval (ours)", "11.0 / 22.8", "38.5 / 42.2", "33.0 / 43.0"],
  ["No retrieval (published)", "12.5 / 24.1", "31.0 / 39.6", "30.4 / 42.8"],
  ["External, LlamaIndex (ours)", "19.0 / 25.3", "41.5 / 48.0", "50.5 / 62.5"],
  ["ColBERTv2 [15] (published)", "15.5 / 26.4", "33.4 / 43.3", "43.4 / 57.9"],
  ["**Own retrieval, single-step (ours)**", "**36.0 / 44.2**", "**60.5 / 68.1**", "**58.5 / 74.1**"],
  ["HippoRAG 1 (ColBERTv2) [13] (published)", "19.2 / 29.8", "46.6 / 59.5", "41.8 / 55.0"],
  ["**Own retrieval + subagents, multi-step (ours)**", "**38.0 / 49.0**", "**75.0 / 82.7**", "**65.0 / 79.8**"],
  ["IRCoT (ColBERTv2) [14] (published)", "19.1 / 30.5", "35.4 / 45.1", "45.5 / 58.4"],
  ["IRCoT + HippoRAG 1 (ColBERTv2) [13] (published)", "21.9 / 33.3", "47.7 / 62.7", "45.7 / 59.2"]]),''')
R('''[["**Own retrieval (single-step)**", "**18.0 / 38.0**", "**45.5** / 72.0", "**42.5 / 81.0**"],
  ["HippoRAG 1 (ColBERTv2) [13]", "10.2 / 22.4", "45.4 / **75.7**", "33.8 / 57.9"],
  ["IRCoT + own retrieval (multi-step)", "25.5 / 49.5", "63.5 / 92.0", "54.5 / 90.0"]]),''',
'''[["**Own retrieval, single-step (ours)**", "**18.0 / 38.0**", "**45.5** / 72.0", "**42.5 / 81.0**"],
  ["HippoRAG 1 (ColBERTv2) [13] (published)", "10.2 / 22.4", "45.4 / **75.7**", "33.8 / 57.9"],
  ["IRCoT + own retrieval, multi-step (ours)", "25.5 / 49.5", "63.5 / 92.0", "54.5 / 90.0"]]),''')
R('HippoRAG 1 and IRCoT + HippoRAG numbers are the published ColBERTv2 results [13], [14], [15]; we did not re-run them.',
  'Rows marked "published" are copied from the HippoRAG 1 paper [13], which reports HippoRAG 1, IRCoT [14] and the retrievers BM25 [20], Contriever [24], GTR [25], ColBERTv2 [15] and RAPTOR [26] under the same protocol; we did not re-run them. The main comparison is with HippoRAG 1 (ColBERTv2), the best version in that paper.')
R('Three numbers are very close and should be read as ties:',
  'Our system is also ahead of every other published method in these tables (BM25, Contriever, GTR, ColBERTv2, RAPTOR, HippoRAG 1 with Contriever, and IRCoT with BM25, Contriever or ColBERTv2) on every number. Three numbers against HippoRAG 1 (ColBERTv2) are very close and should be read as ties:')

# --- new references ---
R(' "[23] S. Ramírez, \\"FastAPI,\\" documentation. [Online]. Available: https://fastapi.tiangolo.com",\n]',
  ' "[23] S. Ramírez, \\"FastAPI,\\" documentation. [Online]. Available: https://fastapi.tiangolo.com",\n'
  ' "[24] G. Izacard, M. Caron, L. Hosseini, S. Riedel, P. Bojanowski, A. Joulin, and E. Grave, \\"Unsupervised dense information retrieval with contrastive learning,\\" Trans. Mach. Learn. Res., 2022.",\n'
  ' "[25] J. Ni et al., \\"Large dual encoders are generalizable retrievers,\\" in Proc. EMNLP, 2022, pp. 9844-9855.",\n'
  ' "[26] P. Sarthi, S. Abdullah, A. Tuli, S. Khanna, A. Goldie, and C. D. Manning, \\"RAPTOR: Recursive abstractive processing for tree-organized retrieval,\\" in Proc. ICLR, 2024.",\n]')

# --- Appendix C: content carried over from the progress report ---
R('''APPE = [''', '''APPC += [
("h3", "C.9 Prototype graph layer (without Graphiti), from the progress report"),
("p", "{F:proto1} shows the processing steps of the prototype and {F:proto2} the graph it built from the mock corpus (seven invented items in three bubbles). {T:proto} lists the scenarios checked on that corpus."),
("fig", "proto1", "prog_p25_0.png", "Processing pipeline of the prototype graph layer for one item and one bubble", 6.2),
("fig", "proto2", "prog_p25_1.png", "Prototype graph built from the mock corpus (colour = bubble; stars = global entities across bubbles)", 6.0),
("table", "proto", "Prototype scenarios on the mock corpus", [3000, 6638],
 ["Scenario", "Observed outcome"],
 [["Same entity in several bubbles", "One global entity linked from all three bubbles"],
  ["Alias resolution", "Short name and reworded relation matched to the existing entity and fact"],
  ["Invented entities", "Marked ungrounded, facts excluded, not linked globally"],
  ["Changed fact", "Old fact marked historical with the correct end date; new fact current"],
  ["Old news arriving late", "Newer fact kept current; older fact marked outdated"],
  ["Corroboration", "Two independent sources combined into one higher confidence"],
  ["Provenance", "Every fact carries an item identifier"],
  ["Bubble deletion", "Bubble data and orphaned global entities removed; shared entities kept"]]),
("h3", "C.10 eval-v2 results by question type (after the fixes), from the progress report"),
("table", "evaltype", "eval-v2 correctness by question type (0 to 2)", [2800, 1700, 1700, 1700, 1738],
 ["Configuration", "Single (15)", "Multi-hop (20)", "Time-sensitive (15)", "Freshness (10)"],
 [["Own retrieval + subagents", "2.00", "1.45", "1.93", "1.90"],
  ["Classic + subagents", "2.00", "1.40", "1.87", "1.80"],
  ["Classic", "2.00", "0.40", "1.27", "2.00"],
  ["External (LlamaIndex)", "1.87", "0.00", "1.33", "2.00"],
  ["Graphiti search", "1.73", "0.25", "1.47", "1.30"],
  ["Own retrieval", "2.00", "0.25", "1.60", "0.80"]]),
("h3", "C.11 Ingestion cost after turning off hidden reasoning, from the progress report"),
("table", "ingcost", "Ingestion cost per item (cost check on real items)", [2800, 1700, 1700, 1700, 1738],
 ["Item", "Words", "Facts written", "Cost (USD)", "Time"],
 [["NVIDIA blog post", "2,139", "62", "0.005", "39 s"],
  ["NVIDIA blog post", "1,569", "63", "0.005", "38 s"],
  ["NVIDIA blog post", "589", "34", "0.001", "18 s"]]),
]

APPD = [
("p", "Project coordination was carried out through scheduled team meetings, organised by Omar Bourkab, in Week 1, Week 2, Week 4, Week 6, Week 8 and Week 9. Each meeting lasted about 30 minutes and was used to review progress since the previous meeting, discuss problems and agree on the next steps and priorities. Advisor feedback received during the semester was discussed in these meetings."),
("p", "Day-to-day changes are recorded in the project's Git repository (commit history and the improvement log docs/IMPROVEMENT_LOG.md), which also serves as the project log."),
("h3", "D.1 Week 9 meeting: plan for better results"),
("p", "**Purpose.** The first full benchmark test run showed that the full system (own retrieval with subagents) was already ahead of HippoRAG 1 on answer quality, but single-step own retrieval was behind HippoRAG 1 on several retrieval numbers, and multi-step recall was far below IRCoT + HippoRAG. The meeting was held to plan how to close these gaps."),
("p", "**Decisions.**"),
("bul", [
 "Compare the system with every table of HippoRAG 1 (single-step retrieval, multi-step retrieval, question answering and all-recall), not only with answer quality, and report every number, including those where we are behind.",
 "Use a new development set (100 questions per benchmark, no shared questions with the test set) for all tuning, and run the test set only once with the final setting.",
 "Investigate the causes of the gap first (\\"Unknown\\" answers, ranking of subagent evidence, spread of the walk on 2Wiki) before changing the method.",
 "Try three retrieval ideas proposed by Mohammed Ahmed G Elmejrab: decomposing multi-hop questions into sub-questions, widening the dense seed set from 20 to 50 passages, and re-seeding the walk after the first hop. Keep only what improves the development results.",
 "Add an IRCoT-style multi-step retrieval for a fair comparison with the IRCoT + HippoRAG row.",
 "Run the final evaluation within the remaining language-model budget, one heavy process at a time on the shared laptop.",
]),
("p", "**Outcome.** See Section 6.2: re-seeding was kept, while the wider seed set and question decomposition were rejected on the development data."),
]

APPE = [''')
open(p, 'w', encoding='utf8').write(s)
print(re.findall(r'\d+ Nov', s))
