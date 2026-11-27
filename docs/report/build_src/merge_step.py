"""Final merge: Hocine's abstract and Sections 1-4, references, page numbers. Called from build.py."""
import os, re
import hocine, hocine_fix

NEW_REFS = [
 "[27] Y. Gao et al., \"Retrieval-augmented generation for large language models: A survey,\" arXiv:2312.10997, 2023.",
 "[28] Y. Tang and Y. Yang, \"MultiHop-RAG: Benchmarking retrieval-augmented generation for multi-hop queries,\" arXiv:2401.15391, 2024.",
 "[29] A. Hogan et al., \"Knowledge graphs,\" ACM Computing Surveys, vol. 54, no. 4, pp. 1-37, 2021.",
 "[30] S. Pan, L. Luo, Y. Wang, C. Chen, J. Wang, and X. Wu, \"Unifying large language models and knowledge graphs: A roadmap,\" IEEE Trans. Knowl. Data Eng., vol. 36, no. 7, pp. 3580-3599, 2024.",
 "[31] B. Peng et al., \"Graph retrieval-augmented generation: A survey,\" arXiv:2408.08921, 2024.",
 "[32] D. Edge et al., \"From local to global: A graph RAG approach to query-focused summarization,\" arXiv:2404.16130, 2024.",
 "[33] Z. Guo, L. Xia, Y. Yu, T. Ao, and C. Huang, \"LightRAG: Simple and fast retrieval-augmented generation,\" arXiv:2410.05779, 2024.",
 "[34] X. He et al., \"G-Retriever: Retrieval-augmented generation for textual graph understanding and question answering,\" in Proc. NeurIPS, vol. 37, 2024.",
 "[35] Z. Xiang et al., \"When to use graphs in RAG: A comprehensive analysis for graph retrieval-augmented generation,\" in Proc. ICLR, 2026.",
 "[36] Neo4j, Inc., \"Neo4j graph database.\" [Online]. Available: https://neo4j.com",
 "[37] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, \"RAGAs: Automated evaluation of retrieval augmented generation,\" in Proc. EACL: System Demonstrations, 2024, pp. 150-158.",
 "[38] J. Saad-Falcon, O. Khattab, C. Potts, and M. Zaharia, \"ARES: An automated evaluation framework for retrieval-augmented generation systems,\" in Proc. NAACL, 2024, pp. 338-354.",
 "[39] D. Ru et al., \"RAGChecker: A fine-grained framework for diagnosing retrieval-augmented generation,\" in Proc. NeurIPS, vol. 37, 2024.",
]

def para_bounds(d, needle):
    i = d.index(needle)
    s = max(d.rfind("<w:p>", 0, i), d.rfind("<w:p ", 0, i))
    e = d.index("</w:p>", i) + 6
    return s, e

def apply(d, out_dir):
    os.makedirs(os.path.join(out_dir, 'word', 'media'), exist_ok=True)
    hd = hocine.load()
    ab, s12, s34 = [hocine.clean(x) for x in hocine.segments(hd)]
    ab, s12, s34 = hocine_fix.fix(ab, s12, s34)
    body, rels = hocine_fix.images(s12 + s34, out_dir)
    # abstract: placeholder .. key words paragraph
    s, _ = para_bounds(d, "[Provide a comprehensive summary of the completed project.")
    _, e = para_bounds(d, "at least 3, at most 5 keywords should be written")
    d = d[:s] + ab + d[e:]
    # sections 1-4
    s, _ = para_bounds(d, "<w:t>1. Introduction</w:t>")
    e, _ = para_bounds(d, '<w:t xml:space="preserve">5. Testing and Validation</w:t>')
    d = d[:s] + body + d[e:]
    # page numbers (footer, none on the cover page)
    sect = re.search(r"<w:sectPr[^>]*>", d)
    d = d[:sect.end()] + '<w:footerReference w:type="default" r:id="rIdFooter1"/>' + d[sect.end():]
    d = d.replace("<w:cols w:space=\"720\"/>", "<w:cols w:space=\"720\"/><w:titlePg/>", 1) if "<w:titlePg/>" not in d else d
    footer = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
              '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
              '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
              '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
              '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
              '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr><w:t>1</w:t></w:r>'
              '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
    open(os.path.join(out_dir, "word", "footer1.xml"), "w", encoding="utf8").write(footer)
    rels.append('<Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>')
    rp = os.path.join(out_dir, "word", "_rels", "document.xml.rels")
    r = open(rp, encoding="utf8").read().replace("</Relationships>", "".join(rels) + "</Relationships>")
    open(rp, "w", encoding="utf8").write(r)
    cp = os.path.join(out_dir, "[Content_Types].xml")
    c = open(cp, encoding="utf8").read()
    c = c.replace("</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>')
    open(cp, "w", encoding="utf8").write(c)
    np = os.path.join(out_dir, "word", "numbering.xml")
    patched = hocine_fix.numbering_patch(open(np, encoding="utf8").read())
    open(np, "w", encoding="utf8").write(patched)
    return d
