import os, re, shutil
from hocine import R, remap, SEC2_MAP, SEC34_MAP, HOC


def fix(ab, s12, s34):
    # ---------- abstract ----------
    ab = R(ab, "(News, Finance and Research etc..)", "(for example News, Finance and Research)")
    ab = R(ab, "The system was compared with a Classical RAG and published GraphRAG methods (Hippo RAG so far) on the full corpora of three public multi-hop benchmarks. on 200 test questions",
           "The system was compared with a vector-only RAG pipeline and with the published results of HippoRAG 1 on the full corpora of three public multi-hop benchmarks. On 200 test questions")
    ab = R(ab, "The LlamaIndex pipeline  (plain vector RAG) scored 25.3, 48.0 and 62.5, and the published scores of IRCoT with HippoRAG are on F1 are 33.3, 62.7 and 59.2. Single-step retrieval also exceeded HippoRAG's published passage recall",
           "The LlamaIndex pipeline (plain vector RAG) scored 25.3, 48.0 and 62.5, and the published F1 scores of IRCoT with HippoRAG 1 are 33.3, 62.7 and 59.2. Single-step retrieval also exceeded the published passage recall of HippoRAG 1")
    ab = R(ab, "and the published HippoRAG results, and the multi-step agents loop added", "and the published HippoRAG 1 results, and the multi-step agent loop added")
    # ---------- section 1 ----------
    s12 = R(s12, "This project sits in artificial intelligence engineering department, in the area", "This project belongs to the field of artificial intelligence engineering, in the area")
    s12 = R(s12, "(RAG). Where Instead of answering", "(RAG). Instead of answering")
    s12 = R(s12, "often the top ten or 5,", "often the top five or ten,")
    s12 = R(s12, "Time causes a second problem as outdated facts and recent one can cause contradiction in the system leading to incorrect answers.",
            "Time causes a second problem: an outdated fact and the newer fact that replaced it can both be retrieved, and the contradiction can lead to an incorrect answer.")
    i = s12.index("Another issue is that it lacks ability")
    j = s12.index("</w:t>", i)
    s12 = s12[:i] + "A third issue is that classic RAG has difficulty with questions about a whole collection, such as &quot;which trends are the most common in these documents?&quot;, because no single passage holds the answer." + s12[j:]
    s12 = R(s12, "This turns text into nodes and edges done by an LLM, in a step called extraction.", "Turning text into nodes and edges is done by an LLM, in a step called extraction.")
    s12 = R(s12, "about the same thing so deciding when two names refer to the same real-world thing is called entity resolution.",
            "about the same thing. Deciding when two names refer to the same real-world thing is called entity resolution.")
    s12 = R(s12, " Table 1 explains the terms used in the rest of the report.", "")
    s12 = R(s12, "but has weaknesses for this kind of questions; ", "but has the following weaknesses for this kind of question:")
    s12 = R(s12, "the running cost stay reasonable", "the running cost stays reasonable")
    s12 = R(s12, "the boundaries are using open-source tools and publicly available models (MIT or Apache licence) where possible, real-time updates without heavy cloud infrastructure, and a focus on",
            "The project uses open-source tools and publicly available models (MIT or Apache licence) where possible, supports real-time updates without heavy cloud infrastructure, and focuses on")
    s12 = R(s12, "We inspire that our retrieval relevance, response quality and the ability to update the knowledge graph from streaming data is good. ",
            "The system is evaluated on retrieval relevance, answer quality and the ability to update the knowledge graph from streaming data.")
    s12 = R(s12, " Everything except the LLM runs on one machine, limiting what can be done. ",
            " Everything except the LLM runs on one laptop with an NVIDIA RTX 3060 GPU (6 GB), which limits the size of the experiments.")
    s12 = R(s12, "a comparison with the objectives in Table 2", "a comparison with the objectives")
    s12 = s12.replace("OmniStream RAG", "OmniStreamRAG")
    ab = ab.replace("OmniStream RAG", "OmniStreamRAG")
    # ---------- section 2 ----------
    s12 = R(s12, "against a vector baseline, and beating HippoRAG 1.", "against a vector baseline and the published results of HippoRAG 1 [HIPPO].")
    i2 = s12.index("<w:t>2. Literature Review")
    s12 = s12[:i2] + remap(s12[i2:], SEC2_MAP)
    s12 = s12.replace("[HIPPO]", "[13]")
    # ---------- sections 3-4 ----------
    s34 = R(s34, "so the final setting also ranks passages, following HippoRAG 2 [4].", "so the final setting also ranks passages.")
    s34 = R(s34, "HippoRAG 2 release [4]: 11,656, 6,119 and 9,811 passages", "Released benchmark subsets: 11,656, 6,119 and 9,811 passages")
    s34 = R(s34, "The HippoRAG 2 release of MuSiQue, 2WikiMultiHopQA and HotpotQA was stored", "The released subsets of MuSiQue, 2WikiMultiHopQA and HotpotQA were stored")
    s34 = R(s34, "within about three points.", "within about four points.")
    s34 = R(s34, "Workstation with an NVIDIA RTX 3060 GPU", "Laptop with an NVIDIA RTX 3060 GPU (6 GB)")
    s34 = R(s34, "350 real items (115 News, 115 Finance, 120 Research), 18 Sep to 12 Nov 2026, 25 verified changed facts",
            "350 real items (115 News, 115 Finance, 120 Research), 25 verified changed facts")
    s34 = R(s34, "87 (27 development, 60 test); invalid questions excluded with a recorded reason",
            "87 written, 79 scored (24 development, 55 held-out test); invalid questions excluded with a recorded reason")
    s34 = remap(s34, SEC34_MAP)
    s34 = s34.replace("OmniStream RAG", "OmniStreamRAG")
    # 4.1
    s34 = R(s34, "The team met most weekends. At these meetings the work was divided between the members, and each member then developed their part together; ",
            "The team held regular coordination meetings (Appendix D). At these meetings the work was divided between the members, and each member then developed their part.")
    s34 = R(s34, "<w:t>Dates</w:t>", "<w:t>Weeks</w:t>")
    for old, new in [("1 to 15 Oct", "W1 to W2"), ("15 Oct to 8 Nov", "W2 to W7"), ("9 to 12 Nov", "W8"),
                     ("<w:t>13 Nov</w:t>", "<w:t>W8</w:t>"), ("16 to 17 Nov", "W9"), ("18 to 20 Nov", "W9")]:
        s34 = R(s34, old, new)
    s34 = R(s34, "(Mohammed Elmejrab Matin Rahimi)", "(Matin Rahimi and Mohammed Ahmed G Elmejrab)")
    s34 = R(s34, "Version 1.0 of the specification and the Graphiti-based graph writer (11 Nov). The query path was merged and aligned with the graph writer (11 Nov). Interface pages, REST API and the evaluation harness with six configurations, with first results on the eval-v2 set (12 Nov).",
            "Version 1.0 of the specification and the Graphiti-based graph writer. The query path was merged and aligned with the graph writer. Interface pages, REST API and the evaluation harness with six configurations, with first results on the eval-v2 set.")
    s34 = R(s34, "Full-corpus test run (19 Nov) and final test run with the chosen setting (20 Nov). New React web interface (20 Nov).",
            "First full-corpus test run and final test run with the chosen setting. New React web interface.")
    s34 = R(s34, " stores and the SQLite state used by the rest of the system (11 Nov).", " stores and the SQLite state used by the rest of the system.")
    # 4.2 tests: align with Section 5.2
    i = s34.index("The repository also holds 1,414 automated tests.")
    j = s34.index("</w:t>", i)
    k = s34.index("are run on request.", i)
    assert k < j
    s34 = s34[:i] + ("When the final results were produced, the offline test suite had 1,321 tests (1,320 passed and 1 skipped, Section 5.2). "
                     "These tests use recorded language model replies and an in-memory graph; integration and live tests need a running Neo4j database "
                     "or a live language model and are run on request. The later interface work added further tests.") + s34[k + len("are run on request."):]
    # 4.3 contributions: align with the individual contributions table
    s34 = R(s34, " He also built the first interface pages and the REST API (C6).", "")
    s34 = R(s34, " built the first version of the ingestion pipeline, the Neo4j graph store and the web user interface.",
            " built the ingestion pipeline, the Neo4j graph store, the REST API and the web user interface, which he later improved.")
    # 4.5: the starting-entity diagnosis referred to in Section 6.2
    m = re.search(r"<w:tr[ >](?:(?!<w:tr[ >]).)*?Hidden reasoning by the new model.*?</w:tr>", s34, re.S)
    row = m.group(0)
    cells = re.findall(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", row)
    assert len(cells) == 3, len(cells)
    new_texts = ["Weak multi-hop retrieval at first",
                 "In the first synthetic run, the full system scored 0.00 of 2 on multi-hop questions. A controlled diagnosis that changed one factor at a time showed that retrieval often started from the wrong entities: when the correct starting entities were given, the number of multi-hop questions with all evidence found rose from 1 of 20 to 14 of 20.",
                 "Starting entities are now also taken from facts whose wording matches the question, from the entity types the question asks about and from the best dense passages, weighted by how specific each entity is. After three rounds of fixes, each reviewed independently, multi-hop correctness reached 1.45 of 2."]
    new_row = row
    for (o, t, c), nt in zip(cells, new_texts):
        new_row = new_row.replace(o + t + c, '<w:t xml:space="preserve">' + nt + c, 1)
    s34 = s34.replace(row, new_row + row, 1)
    s34 = R(s34, "<w:t>FastAPI, Uvicorn, Jinja2, HTMX (MIT/BSD)</w:t>", "<w:t>FastAPI [23], Uvicorn, Jinja2, HTMX (MIT/BSD)</w:t>")
    s34 = R(s34, "built-in vector indexes; one database for all bubbles", "built-in vector indexes [12]; one database for all bubbles")
    s34 = R(s34, "<w:t>Chroma 1.5 (Apache 2.0), embedded</w:t>", "<w:t>Chroma 1.5 (Apache 2.0), embedded [6]</w:t>")
    s34 = R(s34, "<w:t>openai client (Apache 2.0) to an OpenAI-compatible endpoint</w:t>", "<w:t>openai client (Apache 2.0) to an OpenAI-compatible endpoint (OpenRouter [22])</w:t>")
    s34 = R(s34, "<w:t>NetworkX, RapidFuzz, NumPy</w:t>", "<w:t>NetworkX, RapidFuzz [5], NumPy</w:t>")
    s34 = R(s34, "15 single-bubble, 20 multi-hop, 15 changed-fact, 10 freshness", "15 single-bubble, 20 multi-hop, 15 time-sensitive (changed facts), 10 freshness")
    return ab, s12, s34


def numbering_patch(num_xml):
    n = open(os.path.join(HOC, "word", "numbering.xml"), encoding="utf8").read()
    a = re.search(r'<w:abstractNum [^>]*w:abstractNumId="9"[^>]*>.*?</w:abstractNum>', n, re.S).group(0)
    a = re.sub(r' w15:\w+="[^"]*"', "", a).replace('w:abstractNumId="9"', 'w:abstractNumId="90"', 1)
    a = re.sub(r' w:tplc="[^"]*"', "", a)
    i = num_xml.index("<w:num ")
    num_xml = num_xml[:i] + a + num_xml[i:]
    return num_xml.replace("</w:numbering>", '<w:num w:numId="10"><w:abstractNumId w:val="90"/></w:num></w:numbering>')


def images(seg, out_dir):
    add = []
    for rid, fn in {"rId6": "image1.png", "rId7": "image2.png", "rId8": "image3.png"}.items():
        new = "rIdHoc" + rid[3:]
        seg = seg.replace(f'r:embed="{rid}"', f'r:embed="{new}"')
        shutil.copy(os.path.join(HOC, "word", "media", fn), os.path.join(out_dir, "word", "media", "hoc_" + fn))
        add.append(f'<Relationship Id="{new}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/hoc_{fn}"/>')
    return seg, add
