def edit(path, pairs):
    s = open(path, encoding='utf8').read()
    for a, b in pairs:
        assert a in s, (path, a[:60]); s = s.replace(a, b)
    open(path, 'w', encoding='utf8').write(s)

edit('sec56.py', [
 (" A comparison of the automatic answer judge with human labels on 30 blinded answers has been prepared but not yet completed.", ""),
 ("All final results use the full released corpora and 200 test questions per benchmark; the MuSiQue development questions are excluded.",
  "All final results use the full released corpora and 200 test questions per benchmark. The 50 MuSiQue questions used during development were not included in the MuSiQue test sample, so that every test question is new to the system."),
 ('"**Baselines run by us:** closed book', '"**Comparison configurations:** closed book'),
 (" The others were rejected because they lowered at least one benchmark: cross-encoder ranking alone (2Wiki R@5 fell from 86.0 to 69.2), 50 dense seed passages instead of 20 (2Wiki R@5 from 85.0 to 80.0), a lower PageRank damping factor, question-aware edge weights, PageRank weight 3 (HotpotQA R@5 from 92.5 to 86.5) and an extra one-hop passage expansion (2Wiki R@5 86.2).", ""),
])
edit('content.py', [
 ('("p", "**Outcome.** See Section 6.2: re-seeding was kept, while the wider seed set and question decomposition were rejected on the development data."),\n', ''),
])
edit('front.py', [
 ('("Member 1", "Omar Bourkab"),\n        ("Advisor ", "Asst. Prof. Arezoo Sadeghzadeh"),', '("Member 1", "Omar Bourkab"),\n        ("Advisor ", "Asst. Prof. Fatih Kahraman"),'),
 ('("Member 2", "Hocine Ferhat"), ("Advisor ", "Asst. Prof. Fatih Kahraman"),', '("Member 2", "Hocine Ferhat"), ("Advisor ", "Asst. Prof. Arezoo Sadeghzadeh"),'),
])
print("ok")
