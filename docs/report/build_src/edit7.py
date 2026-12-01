"""New measurements: T-03 re-run (10/10), flood simulation (SC-4), current unit-test count, T-13 budget reason."""
def edit(path, pairs):
    s = open(path, encoding='utf8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a)); s = s.replace(a, b)
    open(path, 'w', encoding='utf8').write(s)

edit('sec56.py', [
 ('["T-01", "Offline unit test suite (pytest)", "All tests pass", "1,320 passed, 1 skipped", "Pass"],',
  '["T-01", "Offline unit test suite (pytest)", "All tests pass", "1,335 passed, 1 skipped", "Pass"],'),
 ('"Used during integration to protect the shared data model; not re-run for this draft because the Docker engine was unavailable on the test machine", "Not re-run"],',
  '"10 of 10 passed; each test starts its own temporary Neo4j container, so the project database is not touched", "Pass"],'),
 ('"Scheduled before the final submission", "Open"],',
  '"Not run: building the test graph and answering the questions needs about 3 to 4 USD of language-model credit, more than the remaining credit (Section 7.1)", "Open"],\n'
  ' ["T-14", "Flood simulation (SC-4): more than 20 updates per 60 s from one source, no language-model calls", "100% of redundant payloads stopped before the job queue; no new article lost", "840 of 840 stopped: 300 exact replays sent at the same time, 140 disguised replays (tracking parameters, trailing slash, case and spacing changes), 400 replays mixed with 20 new articles (all 20 queued). 100 copies with one changed word are not duplicates; the hourly cap let 30 through", "Pass"],'),
 ('"The proposed sliding-window detector was replaced by SHA-256 duplicate checks and per-source hourly limits, which are unit-tested; a flood simulation has not been run yet", "Partial"],',
  '"The proposed sliding-window detector was replaced by SHA-256 duplicate checks and per-source hourly limits. In the flood simulation (T-14), 840 of 840 redundant payloads (exact and disguised replays, up to 420 updates in one burst) were stopped before the job queue, and no new article was lost. Copies that change the text are not detected as redundant; the hourly cap limits them", "Yes"],'),
])

edit('content.py', [
 ('["Flood resilience at 20 updates per minute (proposal)", "Partially met", "Replaced by duplicate checks and per-source limits; no flood simulation yet."]]),',
  '["Flood resilience at 20 updates per minute (proposal)", "Met (different method)", "Duplicate checks and per-source limits instead of the proposed detector; the flood simulation stopped 840 of 840 redundant payloads (T-14)."]]),'),
 ('  ["Flood simulation (SC-4)", "The proposed sliding-window detector was replaced by duplicate checks and per-source limits, which are unit-tested. A separate simulation was postponed for lack of time.", "Not run"],\n', ''),
 ('["Held-out real-data test (T-13, 55 questions)", "Run only once, after the final setting is frozen, so that its result cannot influence any choice. The setting was frozen only after the benchmark improvements.", "Planned once, at the end"],',
  '["Held-out real-data test (T-13, 55 questions)", "Run only once, after the final setting is frozen, so that its result cannot influence any choice. The setting was frozen only after the benchmark improvements, and by then the remaining language-model credit (about 2 USD) was below the 3 to 4 USD needed to build the test graph and answer the questions.", "Not run (budget)"],'),
])

edit('hocine_fix.py', [
 ('the offline test suite had 1,321 tests (1,320 passed and 1 skipped, Section 5.2). ',
  'the offline test suite had 1,336 tests (1,335 passed and 1 skipped, Section 5.2). '),
])
print("ok")
edit('content.py', [
 ('["Held-out real-data test (added)", "Not met yet", "Planned once, before the final submission."],',
  '["Held-out real-data test (added)", "Not met", "Not run: the remaining language-model credit was not enough (Section 7.1)."],'),
])
print("ok2")
