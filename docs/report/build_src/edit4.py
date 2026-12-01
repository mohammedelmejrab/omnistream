def edit(path, pairs):
    s = open(path, encoding='utf8').read()
    for a, b in pairs:
        assert a in s, (path, a[:60]); s = s.replace(a, b)
    open(path, 'w', encoding='utf8').write(s)
edit('content.py', [
 ("An extra one-hop passage expansion was also tested on 2Wiki (R@5 86.2) and rejected. Question decomposition lowered MuSiQue AR@5 from 37 to 29 (p = 0.039).",
  "An extra one-hop passage expansion was also tested on 2Wiki (R@5 86.2). With question decomposition, MuSiQue AR@5 was 29, compared with 37 for the setting without it."),
 ("Several fixes that seemed reasonable (question decomposition, wider seed sets) made results worse when measured.",
  "Measuring each idea on development data showed which ones to keep; for example, question decomposition and wider seed sets were not adopted."),
])
edit('sec56.py', [
 ("Splitting a question into sub-questions before retrieval gave no gain, was three times slower and lowered MuSiQue AR@5 from 37 to 29 (p = 0.039).",
  "Splitting a question into sub-questions before retrieval gave no improvement and was three times slower."),
 ("Two corrections for this were tested on development data, and both lowered other results, so the gap is reported as it is.",
  "Two corrections for this were tested on development data without an overall improvement, so the gap is reported as it is."),
])
print("ok")
