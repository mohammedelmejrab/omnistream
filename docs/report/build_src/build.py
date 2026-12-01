import os, re, shutil, zipfile, struct
from xml.sax.saxutils import escape
from final_content import MAIN, REFS, APPC, APPD, APPE, APPA, APPB
import front

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, "..", "tpl")
OUT_DIR = os.path.join(HERE, "out")
OUT = os.path.join(HERE, "OmniStreamRAG_Final_Report_Sections5-9.docx")

FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>'

# ---- numbering of captions (cached values; fields update in Word) ----
order = {"T": [], "F": []}
def scan(items):
    for it in items:
        if it[0] == "table": order["T"].append(it[1])
        if it[0] == "fig": order["F"].append(it[1])
scan(MAIN); scan(APPA); scan(APPB); scan(APPC); scan(APPD)
num = {k: {key: i + 1 for i, key in enumerate(v)} for k, v in order.items()}
bm_id = [100]

def run(text, bold=False, size=22, italic=False, color=None):
    rpr = FONT + ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "") + \
          (f'<w:color w:val="{color}"/>' if color else "") + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'

def field(instr, cached, bold=False, size=22):
    rpr = FONT + ("<w:b/>" if bold else "") + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return (f'<w:r><w:rPr>{rpr}</w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:rPr>{rpr}</w:rPr><w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            f'<w:r><w:rPr>{rpr}</w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:rPr>{rpr}</w:rPr><w:t>{cached}</w:t></w:r>'
            f'<w:r><w:rPr>{rpr}</w:rPr><w:fldChar w:fldCharType="end"/></w:r>')

def bm(kind, key): return f"_Ref{kind}_{key}"

def inline(text, size=22, bold_all=False):
    out = []
    for part in re.split(r"(\*\*.+?\*\*|\{[TF]:\w+\})", text):
        if not part: continue
        m = re.fullmatch(r"\{([TF]):(\w+)\}", part)
        if m:
            k, key = m.groups()
            word = "Table" if k == "T" else "Figure"
            out.append(run(word + " ", bold_all, size))
            out.append(field(f"REF {bm(k, key)} \\h", num[k][key], bold_all, size))
        elif part.startswith("**"):
            out.append(run(part[2:-2], True, size))
        else:
            out.append(run(part, bold_all, size))
    return "".join(out)

def p(text, after=120, jc=None, size=22, keep=False, bold_all=False, style=None, ind=None):
    ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + ("<w:keepNext/>" if keep else "") + \
          f'<w:spacing w:before="0" w:after="{after}"/>' + (ind or "") + (f'<w:jc w:val="{jc}"/>' if jc else "")
    return f'<w:p><w:pPr>{ppr}</w:pPr>{inline(text, size, bold_all)}</w:p>'

def heading(text, lvl):
    return f'<w:p><w:pPr><w:pStyle w:val="Heading{lvl}"/></w:pPr><w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'

def caption(kind, key, text, before_obj):
    word = "Table" if kind == "T" else "Figure"
    i = bm_id[0]; bm_id[0] += 1
    rpr_b = True
    xml = (f'<w:p><w:pPr><w:pStyle w:val="Caption"/>{"<w:keepNext/>" if before_obj else ""}'
           f'<w:spacing w:before="{120 if before_obj else 60}" w:after="{80 if before_obj else 200}"/>'
           f'{"" if before_obj else "<w:jc w:val=\"center\"/>"}</w:pPr>'
           + run(word + " ", rpr_b, 22, color="000000")
           + f'<w:bookmarkStart w:id="{i}" w:name="{bm(kind, key)}"/>'
           + field(f"SEQ {word} \\* ARABIC", num[kind][key], rpr_b).replace("<w:b/>", '<w:b/><w:color w:val="000000"/>')
           + f'<w:bookmarkEnd w:id="{i}"/>' + run(". " + text, rpr_b, 22, color="000000") + "</w:p>")
    return xml

def cell(text, w, header=False, shade=None):
    sh = '<w:shd w:val="clear" w:color="auto" w:fill="2E4057"/>' if header else (
        f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else "")
    if header:
        content = f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="20" w:after="20"/><w:jc w:val="center"/></w:pPr>{run(text, True, 18, color="FFFFFF")}</w:p>'
    else:
        content = f'<w:p><w:pPr><w:spacing w:before="20" w:after="20"/></w:pPr>{inline(text, 18)}</w:p>'
    return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{sh}</w:tcPr>{content}</w:tc>'

def table(widths, header, rows):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    x = (f'<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/>'
         f'<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
         f'<w:tblGrid>{grid}</w:tblGrid>')
    x += '<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(cell(h, w, True) for h, w in zip(header, widths)) + "</w:tr>"
    for r, row in enumerate(rows):
        shade = "F0F4F8" if r % 2 == 1 else None
        x += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cell(t, w, shade=shade) for t, w in zip(row, widths)) + "</w:tr>"
    return x + "</w:tbl>" + '<w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>'

images = []
EQS = []
def png_size(path):
    with open(path, "rb") as f:
        f.read(16); w, h = struct.unpack(">II", f.read(8))
    return w, h

def figure(key, png, text, width_in):
    rid = f"rIdImg{len(images) + 1}"
    images.append((rid, png))
    w, h = png_size(os.path.join(HERE, png))
    cx = int(width_in * 914400); cy = int(cx * h / w)
    n = len(images)
    drawing = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
               f'<wp:docPr id="{500 + n}" name="Figure {n}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
               f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{500 + n}" name="{png}"/><pic:cNvPicPr/></pic:nvPicPr>'
               f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
               f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
               f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/></w:pPr>{drawing}</w:p>'
            + caption("F", key, text, False))

def render(items):
    x = []
    for it in items:
        t = it[0]
        if t in ("h1", "h2", "h3"): x.append(heading(it[1], int(t[1])))
        elif t == "p": x.append(p(it[1]))
        elif t == "bul":
            for b in it[1]: x.append(p(b, after=60, style="ListBullet"))
            x.append('<w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>')
        elif t == "code":
            for ln in it[1]:
                x.append('<w:p><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="284"/></w:pPr>'
                         f'<w:r><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t xml:space="preserve">{escape(ln)}</w:t></w:r></w:p>')
            x.append('<w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>')
        elif t == "num":
            for n, b in enumerate(it[1], 1):
                x.append(p(f"{n}. " + b, after=40, ind='<w:ind w:left="567" w:hanging="283"/>'))
            x.append('<w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>')
        elif t == "table":
            _, key, cap, widths, header, rows = it
            assert sum(widths) <= 9638, (key, sum(widths))
            x.append(caption("T", key, cap, True)); x.append(table(widths, header, rows))
        elif t == "fig": x.append(figure(*it[1:]))
        elif t == "eq":
            # UnicodeMath text; the Word step converts these paragraphs to equations
            EQS.append(it[1])
            x.append('<w:p><w:pPr><w:keepLines/><w:spacing w:before="60" w:after="120"/><w:jc w:val="center"/></w:pPr>'
                     f'<w:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="22"/></w:rPr><w:t xml:space="preserve">{escape(it[1])}</w:t></w:r></w:p>')
    return "".join(x)

PAGE = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
main_xml = render(MAIN)
refs_xml = heading("References", 1) + "".join(
    p(r, after=80, ind='<w:ind w:left="567" w:hanging="567"/>', size=22) for r in REFS)
appc_xml = render(APPC)
appe_xml = render(APPE)
appd_xml = render(APPD)
appa_xml = render(APPA)
appb_xml = render(APPB)

# ---- assemble ----
if os.path.exists(OUT_DIR): shutil.rmtree(OUT_DIR)
shutil.copytree(TPL, OUT_DIR)
dp = os.path.join(OUT_DIR, "word", "document.xml")
d = open(dp, encoding="utf8").read()
start = d.index('<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>5. Testing and Validation')
endA = d.index('<w:p><w:r><w:br w:type="page"/></w:r></w:p><w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>APPENDIX A')
d = d[:start] + main_xml + PAGE + refs_xml + d[endA:]
def replace_placeholder(doc, head, new):
    i = doc.index(f"<w:t>{head}</w:t>")
    ps = doc.index("<w:p>", i); pe = doc.index("</w:p>", ps) + 6
    return doc[:ps] + new + doc[pe:]
d = replace_placeholder(d, "APPENDIX A: Source Code and Repository", appa_xml)
d = replace_placeholder(d, "APPENDIX B: User Manual / Installation Guide", appb_xml)
d = replace_placeholder(d, "APPENDIX C: Test Data and Additional Results", appc_xml)
d = replace_placeholder(d, "APPENDIX D: Meeting Minutes and Project Logs", appd_xml)
d = replace_placeholder(d, "APPENDIX E: Poster / Presentation Slides", appe_xml)
d = front.apply(d)
import merge_step
d = merge_step.apply(d, OUT_DIR)
for ns, uri in [("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"),
                ("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")]:
    if f"xmlns:{ns}=" not in d[:3000]:
        d = d.replace("<w:document ", f'<w:document xmlns:{ns}="{uri}" ', 1)
open(dp, "w", encoding="utf8").write(d)

# rels, media, content types
os.makedirs(os.path.join(OUT_DIR, "word", "media"), exist_ok=True)
rp = os.path.join(OUT_DIR, "word", "_rels", "document.xml.rels")
r = open(rp, encoding="utf8").read()
for rid, png in images:
    shutil.copy(os.path.join(HERE, png), os.path.join(OUT_DIR, "word", "media", png))
    r = r.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{png}"/></Relationships>')
open(rp, "w", encoding="utf8").write(r)
cp = os.path.join(OUT_DIR, "[Content_Types].xml")
c = open(cp, encoding="utf8").read()
if 'Extension="png"' not in c:
    c = c.replace("<Default Extension=\"rels\"", '<Default Extension="png" ContentType="image/png"/><Default Extension="rels"', 1)
open(cp, "w", encoding="utf8").write(c)
# Times New Roman as the document body font (headings keep the template style, as in the progress report)
sp = os.path.join(OUT_DIR, "word", "styles.xml")
st = open(sp, encoding="utf8").read()
st = st.replace('<w:rPrDefault><w:rPr><w:rFonts w:asciiTheme="minorHAnsi" w:eastAsiaTheme="minorEastAsia" w:hAnsiTheme="minorHAnsi" w:cstheme="minorBidi"/>',
                '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>', 1)
open(sp, "w", encoding="utf8").write(st)
# ask Word to refresh fields (table/figure numbers) on open
setp = os.path.join(OUT_DIR, "word", "settings.xml")
se = open(setp, encoding="utf8").read()
open(setp, "w", encoding="utf8").write(se)

if os.path.exists(OUT): os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT_DIR):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, OUT_DIR).replace("\\", "/")
            z.write(full, arc)
open(os.path.join(HERE, "equations.txt"), "w", encoding="utf8").write(chr(10).join(EQS))
print("written", OUT, "tables", len(order["T"]), "figures", len(order["F"]))
