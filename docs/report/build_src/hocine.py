"""Merge Hocine's abstract and Sections 1-4 into the report, with consistency fixes."""
import os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
HOC = os.path.join(HERE, "..", "hocm")  # unpacked, runs merged

def load():
    return open(os.path.join(HOC, "word", "document.xml"), encoding="utf8").read()

def para_start(d, i):
    return d.rindex("<w:p ", 0, i) if d.rfind("<w:p ", 0, i) > d.rfind("<w:p>", 0, i) else d.rindex("<w:p>", 0, i)

def segments(d):
    a = d.index("<w:t>ABSTRACT</w:t>")
    a_end = d.index("</w:p>", a) + 6
    toc = d.index("<w:t>TABLE OF CONTENTS</w:t>")
    pb = d.rindex('<w:br w:type="page"/>', 0, toc)
    abstract = d[a_end:para_start(d, pb)]
    s1 = para_start(d, d.index("<w:t>1. Introduction</w:t>"))
    s3 = para_start(d, d.index("<w:t>3. Methodology and Technical Approach</w:t>"))
    s5 = para_start(d, d.index("<w:t>5. Testing and Validation</w:t>"))
    return abstract, d[s1:s3], d[s3:s5]

SEC2_MAP = {1: 17, 2: 27, 3: 14, 4: 11, 5: 10, 6: 9, 7: 28, 8: 29, 9: 30, 10: 31, 11: 32, 12: 33, 13: 34,
            14: 35, 15: 1, 16: 36, 17: 37, 18: 38, 19: 39, 20: 3}
SEC34_MAP = {1: 13, 2: 7, 3: 8, 5: 14, 6: 2, 7: 4, 8: 9, 9: 10, 10: 11, 11: 20, 12: 18, 13: 19}

def remap(xml, mapping, start_marker=None):
    def fix_t(m):
        txt = m.group(2)
        txt = re.sub(r"\[(\d+)\]", lambda k: "[%d]" % mapping[int(k.group(1))], txt)
        return m.group(1) + txt + "</w:t>"
    return re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)</w:t>", fix_t, xml)

def R(xml, old, new, count=1):
    assert old in xml, old[:90]
    return xml.replace(old, new, count)

def clean(xml):
    xml = re.sub(r' w14:(paraId|textId)="[^"]*"', "", xml)
    xml = re.sub(r' wp14:(anchorId|editId)="[^"]*"', "", xml)
    xml = re.sub(r' w:rsid\w*="[^"]*"', "", xml)
    xml = xml.replace('<w:lastRenderedPageBreak/>', '')
    return xml
