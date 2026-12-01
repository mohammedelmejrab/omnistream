import fitz, re
t = " ".join(p.get_text() for p in fitz.open("OmniStreamRAG_Final_Report.pdf")).replace("\n", " ")
t = re.sub(r"\s+", " ", t)
body = t[t.find("1. Introduction 1.1 Background"):]
start5 = body.find("5. Testing and Validation 5.1 Test Plan")
hoc = t[t.find("ABSTRACT"):t.find("TABLE OF CONTENTS")] + " " + body[:start5]
sents = re.split(r"(?<=[.;:])\s+", hoc)
print("=== Hocine part: sentences with numbers ===")
for s in sents:
    if re.search(r"\d", s) and not re.match(r"^\s*(Table|Figure) \d+\.", s):
        if any(k in s for k in ["F1", "EM", "R@", "recall", "question", "passage", "test", "USD", "items", "%", "minutes", "hours", "tokens", "GB", "points", "times"]):
            print("-", s[:260])
