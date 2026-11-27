"""Front matter: cover, AI declaration, project team, abbreviations. Used by build.py."""
from xml.sax.saxutils import escape

FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>'

def cover_line(text):
    return ('<w:p><w:pPr><w:spacing w:before="0" w:after="0"/><w:jc w:val="center"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:sz w:val="28"/></w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')

def team_row(label, value):
    return ('<w:tr><w:tc><w:tcPr><w:tcW w:type="dxa" w:w="9638"/></w:tcPr><w:p><w:r><w:rPr><w:sz w:val="22"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(label)}</w:t><w:tab/><w:t xml:space="preserve">: {escape(value)}</w:t></w:r></w:p></w:tc></w:tr>')

TEAM = [("Department 1", "Artificial Intelligence Engineering"), ("Member 1", "Omar Bourkab"),
        ("Advisor ", "Asst. Prof. Fatih Kahraman"),
        ("Department 2", "Artificial Intelligence Engineering"), ("Member 1", "Mohammed Ahmed G Elmejrab"),
        ("Member 2", "Hocine Ferhat"), ("Advisor ", "Asst. Prof. Arezoo Sadeghzadeh"),
        ("Department 3", "Computer Engineering"), ("Member 1", "Matin Rahimi"),
        ("Advisor ", "Asst. Prof. Tarkan Aydin")]

ABBR = [
 ("AAD", "Adversarial Amplification Detection"), ("API", "Application Programming Interface"),
 ("AR@k", "All-recall at k (all gold passages in the top k)"), ("BM25", "Best Matching 25 (keyword ranking function)"),
 ("C1-C7", "System components 1 to 7 of the project plan"), ("CI", "Confidence Interval"),
 ("CMA", "UK Competition and Markets Authority"), ("CPU", "Central Processing Unit"),
 ("DOCX", "Microsoft Word document format"), ("DOJ", "U.S. Department of Justice"),
 ("EFF", "Electronic Frontier Foundation"), ("EM", "Exact Match"),
 ("F1", "Harmonic mean of token precision and recall"), ("FIPS", "Federal Information Processing Standards"),
 ("FTC", "U.S. Federal Trade Commission"), ("GPU", "Graphics Processing Unit"),
 ("GraphRAG", "Graph-based Retrieval-Augmented Generation"), ("HTML", "HyperText Markup Language"),
 ("HTTP", "Hypertext Transfer Protocol"), ("IRCoT", "Interleaving Retrieval with Chain-of-Thought reasoning"),
 ("ISO", "International Organization for Standardization"), ("JSON", "JavaScript Object Notation"),
 ("KG", "Knowledge Graph"), ("LLM", "Large Language Model"), ("MRR", "Mean Reciprocal Rank"),
 ("nDCG", "Normalized Discounted Cumulative Gain"), ("NIST", "U.S. National Institute of Standards and Technology"),
 ("NLI", "Natural Language Inference"), ("NLP", "Natural Language Processing"),
 ("OpenIE", "Open Information Extraction"), ("PDF", "Portable Document Format"),
 ("PII", "Personally Identifiable Information"), ("PPR", "Personalized PageRank"),
 ("QA", "Question Answering"), ("R@k", "Recall at k"), ("RAG", "Retrieval-Augmented Generation"),
 ("RAM", "Random Access Memory"), ("RDF", "Resource Description Framework"),
 ("REST", "Representational State Transfer"), ("RFC", "Request for Comments"),
 ("RRF", "Reciprocal Rank Fusion"), ("RSS", "Really Simple Syndication"), ("SC", "Success Criterion"),
 ("SEC", "U.S. Securities and Exchange Commission"), ("SHA-256", "Secure Hash Algorithm with a 256-bit output"),
 ("UI", "User Interface"), ("URL", "Uniform Resource Locator"), ("USD", "United States Dollar"),
 ("UTC", "Coordinated Universal Time"), ("WP", "Work Package"),
]

ABBR += [("BAAI", "Beijing Academy of Artificial Intelligence"), ("BGE", "BAAI General Embedding (model family)"),
 ("D1-D21", "Design decisions recorded in the system specification"), ("FAISS", "Facebook AI Similarity Search"),
 ("GB", "Gigabyte"), ("GTR", "Generalizable T5-based dense Retriever"), ("ID", "Identifier"), ("MB", "Megabyte"),
 ("RAPTOR", "Recursive Abstractive Processing for Tree-Organized Retrieval"), ("TXT", "Plain text file format"),
 ("W1-W12", "Week 1 to Week 12 of the semester")]
KEEP = {"AAD","API","AR@k","BM25","C1-C7","D1-D21","EM","F1","GraphRAG","IRCoT","JSON","KG","LLM","MRR","nDCG",
        "NLI","NLP","OpenIE","PPR","QA","R@k","RAG","REST","RRF","RSS","SC","SHA-256","UI","W1-W12","WP"}
ABBR = [a for a in ABBR if a[0] in KEEP]
assert len(ABBR) == 30, len(ABBR)
ABBR.sort(key=lambda x: x[0].lower())

def abbr_xml():
    out = []
    for a, m in ABBR:
        out.append('<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="1701"/></w:tabs><w:spacing w:before="0" w:after="60"/></w:pPr>'
                   f'<w:r><w:rPr>{FONT}<w:sz w:val="22"/></w:rPr><w:t xml:space="preserve">{escape(a)}</w:t><w:tab/>'
                   f'<w:t xml:space="preserve">{escape(m)}</w:t></w:r></w:p>')
    return "".join(out)

def apply(d):
    def rep(a, b, count=1):
        assert a in d, a[:60]
        return d.replace(a, b, count)
    # cover
    d = rep("<w:t>THE TITLE OF THE PROJECT GOES HERE</w:t>",
            "<w:t>OmniStreamRAG: Real-Time Multi-Source Graph RAG System</w:t>")
    i = d.index("<w:t>The Names of the Students and their Departments go here,</w:t>")
    ps = d.rindex("<w:p>", 0, i)
    j = d.index("<w:t>Capitalize The First Letters Only</w:t>")
    pe = d.index("</w:p>", j) + 6
    names = "".join(cover_line(t) for t in [
        "Omar Bourkab (Artificial Intelligence Engineering),",
        "Mohammed Ahmed G Elmejrab (Artificial Intelligence Engineering),",
        "Hocine Ferhat (Artificial Intelligence Engineering),",
        "Matin Rahimi (Computer Engineering)"])
    d = d[:ps] + names + d[pe:]
    d = rep('<w:t xml:space="preserve">Advisors: Your Advisor\'s Name Goes Here </w:t>',
            '<w:t xml:space="preserve">Advisors: Asst. Prof. Fatih Kahraman (Artificial Intelligence Engineering),</w:t>')
    d = rep("<w:t>(e.g. Asst. Prof., Assoc. Prof., Prof. ...) and their departments</w:t>",
            "<w:t>Asst. Prof. Arezoo Sadeghzadeh (Artificial Intelligence Engineering), Asst. Prof. Tarkan Aydin (Computer Engineering)</w:t>")
    d = rep("<w:t>June, 2026</w:t>", "<w:t>Nov, 2026</w:t>")
    # AI declaration "Other"
    d = rep("<w:t>Other (please specify): _______________________________________________</w:t>",
            "<w:t>Other: AI coding agents (Claude Code, OpenAI Codex, OpenCode) were used for code implementation, test writing and code review under the team's supervision. All results in this report come from runs executed and checked by the team.</w:t>")
    # project team table
    i = d.index("<w:t>Project Team</w:t>")
    ts = d.index("<w:tbl>", i); te = d.index("</w:tbl>", ts) + 8
    tbl = d[ts:te]
    head = tbl[:tbl.index("<w:tr>")]
    d = d[:ts] + head + "".join(team_row(a, b) for a, b in TEAM) + "</w:tbl>" + d[te:]
    # abbreviations
    a = d.index("<w:t>[List abbreviations used in the report.]</w:t>")
    ps = d.rindex("<w:p>", 0, a); pe = d.index("</w:p>", a) + 6
    d = d[:ps] + abbr_xml() + d[pe:]
    return d
