import fitz, re, collections, front
d = fitz.open("OmniStreamRAG_Final_Report.pdf")
pages = [p.get_text() for p in d]
full = "\n".join(pages)
flat = full.replace("\n", " ")
print("pages", d.page_count)
# page numbers printed at bottom
nums = []
for i, t in enumerate(pages):
    lines = [l.strip() for l in t.strip().split("\n") if l.strip()]
    nums.append(lines[-1] if lines else "")
print("footer numbers:", nums)
# captions sequence
tabs = [int(x) for x in re.findall(r"\nTable (\d+)\. ", full)]
figs = [int(x) for x in re.findall(r"\nFigure (\d+)\. ", full)]
print("table captions", tabs)
print("figure captions", figs)
# references cited vs listed
cited = set(int(x) for x in re.findall(r"\[(\d+)\]", flat.split("References")[0] if False else flat))
listed = set(int(x) for x in re.findall(r"\n\[(\d+)\] ", full))
print("listed refs", sorted(listed))
body = flat[: flat.rfind(" References ")]
cited = set(int(x) for x in re.findall(r"\[(\d+)\]", body))
print("cited not listed", sorted(cited - listed), "listed not cited", sorted(listed - cited))
# abbreviations check
known = {a for a, _ in front.ABBR}
caps = collections.Counter(re.findall(r"\b([A-Z][A-Z0-9]{1,}(?:-[0-9]+)?)\b", body))
skip = {"OK", "II", "III", "IV", "TABLE", "CONTENTS", "LIST", "OF", "TABLES", "FIGURES", "ABBREVIATIONS", "ABSTRACT",
        "FACULTY", "ENGINEERING", "AND", "NATURAL", "SCIENCES", "CAPSTONE", "FINAL", "REPORT", "STUDENT", "DECLARATION",
        "AI", "USAGE", "APPENDIX", "A", "B", "C", "D", "E", "SAME_AS"}
print("unlisted caps:", [(k, v) for k, v in caps.most_common() if k not in known and k not in skip][:80])
for k in ["HippoRAG 2", "OmniStream RAG", "Hippo RAG", "1,414", "Nov, 2026", "Table 1 explains", "met most weekends"]:
    print(k, flat.count(k))
