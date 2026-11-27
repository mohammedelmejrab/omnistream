"""Final content = content.py + corrections (Sections 5-6 rewritten, contributions, appendix cleanup)."""
import content as c
from sec56 import SEC56

def find(items, pred):
    for i, it in enumerate(items):
        if pred(it): return i
    raise KeyError

tables = {it[1]: it for it in c.MAIN if it[0] == "table"}
new56 = []
for it in SEC56:
    if isinstance(it, str):
        new56.append(tables[{"T2": "t2", "T3": "t3", "T4": "t4", "TAR": "tar"}[it]])
    else:
        new56.append(it)

i63 = find(c.MAIN, lambda it: it[:2] == ("h2", "6.3 Comparison with Original Objectives"))
MAIN = new56 + c.MAIN[i63:]

# contributions
CONTRIB = [
 ["Omar Bourkab", "Artificial Intelligence Engineering", "Wrote the project plan (system specification); built the prototype graph layer without Graphiti (extraction, entity merging, contradiction handling, grounding, linking, chunking, mock corpus, 70 tests) and analysed Graphiti's compatibility problems; worked on graph development and improvements and co-developed the C4 graph construction with Hocine Ferhat; took a leading role in drafting and writing the reports; organised the team meetings.", "27%"],
 ["Mohammed Ahmed G Elmejrab", "Artificial Intelligence Engineering", "Integrated all components into one repository; built retrieval and answer generation (C5: query router, our graph retrieval method, multi-hop subagents, verified citations, conflict and time handling); adapted the Graphiti clients to the language-model provider; was responsible for the evaluation part together with Matin Rahimi and proposed running the full benchmark evaluation within the project's budget and hardware limits; built the evaluation harness, the data sets and the benchmark pipeline (C7); improved the retrieval for the benchmarks (passage nodes, rank fusion, re-seeding, fact seeds, IRCoT) and ran the test runs; kept the improvement log; wrote Sections 5 to 9 of this report.", "29%"],
 ["Hocine Ferhat", "Artificial Intelligence Engineering", "Built the ingestion pipeline (C1, C2: source connectors, original store, SHA-256 deduplication, pre-filter, rate limits, replay, job queue), the ingestion router (C3) and the Graphiti-based graph writer with grounding, global entity linking, corroboration and chunking (C4, with Omar Bourkab); designed the SQLite data model; built the REST API, the ingestion endpoints and the command-line tool; built and improved the user interface (C6); wrote the Neo4j integration tests; wrote Sections 1 to 4 of this report.", "28%"],
 ["Matin Rahimi", "Computer Engineering", "Responsible for the evaluation part together with Mohammed Ahmed G Elmejrab: wrote the evaluation plan and a small development data set (10 items, 12 questions), and built early versions of the agent controller and the evaluation harness.", "16%"],
]
k = find(MAIN, lambda it: it[0] == "table" and it[1] == "contrib")
t = MAIN[k]; MAIN[k] = (t[0], t[1], t[2], t[3], t[4], CONTRIB)

def fix_text(items, old, new):
    for i, it in enumerate(items):
        if it[0] == "p" and old in it[1]:
            items[i] = ("p", it[1].replace(old, new)); return
    raise KeyError(old)

fix_text(MAIN, "so the ingestion and graph work (Department 1), the retrieval work and the backend could be built in parallel.",
         "so the ingestion and graph work, the retrieval work, the backend and the user interface could be built in parallel.")

# appendices: no own subsection headings -> bold run-in labels; drop C.9; no source labels
def labels(items):
    out = []
    for it in items:
        if it[0] == "h3":
            out.append(("p", "**" + it[1].replace(", from the progress report", "") + "**"))
        else:
            out.append(it)
    return out

i9 = find(c.APPC, lambda it: it[0] == "h3" and it[1].startswith("C.9"))
i10 = find(c.APPC, lambda it: it[0] == "h3" and it[1].startswith("C.10"))
APPC = c.APPC[:i9] + c.APPC[i10:]
APPC = labels(APPC)
renum = {"C.10 ": "C.9 ", "C.11 ": "C.10 "}
APPC = [("p", it[1].replace("**C.10 ", "**C.9 ").replace("**C.11 ", "**C.10 ")) if it[0] == "p" else it for it in APPC]
APPD = labels(c.APPD)
import merge_step
REFS = c.REFS + merge_step.NEW_REFS
APPE = c.APPE

# guard: forbidden phrases
import json
blob = json.dumps([MAIN, APPC, APPD, APPE])
for bad in ["progress report", "Progress Report", "demonstrated to the advisors", "Failed attempts", "110 USD"]:
    assert bad not in blob, bad

APPA = [
("p", "Repository: https://github.com/mohammedelmejrab/omnistream"),
("p", "Default branch: feat/c5-integration."),
("bul", [
 "src/omnistream/sources, ingest, router: ingestion pipeline and router (C1-C3)",
 "src/omnistream/graph: Graphiti graph writer, graph operations and read adapters (C4)",
 "src/omnistream/retrieval, agents, qa.py: retrieval method, baselines, subagents, answers (C5)",
 "src/omnistream/api, ui: REST API and web interface (C6)",
 "src/omnistream/eval: evaluation harness, data sets, benchmarks, diagnostics (C7)",
 "docs/IMPROVEMENT_LOG.md: every change, setback and result since the first evaluation",
 "docs/RESULTS.md, docs/eval, docs/diagnostics, docs/realdata: results, evaluation, diagnosis and real-data reports",
]),
("p", "Reproduction (Python 3.12, Docker for Neo4j):"),
("code", ["pip install -e .", "python -m pytest -q",
          "omni eval --dataset real-v2 --split dev --rows all --snapshot real-v2-dev"]),
("p", "The prototype graph layer without Graphiti is kept as a separate package (omnistream-graph) with its own README, mock corpus and 70 tests."),
]

APPB = [
("p", "**Requirements.** Python 3.12, the uv package manager, Docker (for Neo4j 5.26) and an OpenAI-compatible language-model endpoint (the project uses OpenRouter with the model deepseek/deepseek-v4.1-flash-1017). An NVIDIA GPU is optional; it speeds up local embedding and reranking."),
("p", "**Installation.**"),
("num", [
 "Clone the repository and enter its folder.",
 "Copy the example configuration file and fill in the values described below.",
 "Install the dependencies; uv creates a virtual environment automatically.",
 "Start Neo4j with Docker Compose (ports 7474 and 7687).",
]),
("code", ["git clone https://github.com/mohammedelmejrab/omnistream.git", "cd omnistream",
          "cp .env.example .env", "uv sync", "docker compose up -d"]),
("p", "**Configuration.** The .env file holds the following settings. The API key is read only from this file; it is never stored in the database or shown in the interface."),
("table", "envvars", "Configuration settings (.env)", [3000, 6638],
 ["Variable", "Purpose"],
 [["LLM_BASE_URL", "OpenAI-compatible endpoint, for example https://openrouter.ai/api/v1"],
  ["LLM_API_KEY", "API key for the language-model endpoint"],
  ["LLM_MODEL", "Model used for extraction, routing and answers"],
  ["JUDGE_MODEL", "Model used by the evaluation judge"],
  ["NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD", "Neo4j connection settings"],
  ["OMNI_ALLOWED_HOSTS", "Extra host names allowed when the server is used beyond localhost"],
  ["FINNHUB_API_KEY", "Optional; enables the Finnhub finance source"]]),
("p", "**Starting the system.** The omni command is the entry point. The first command creates the default bubbles (News, Finance and Research) and their sources; the second starts the REST API and the web interface at http://127.0.0.1:8000."),
("code", ["uv run omni seed", "uv run omni serve"]),
("p", "**Using the web interface.**"),
("bul", [
 "**Ask** (/ui/ask): type a question and receive an answer with numbered citations; clicking a citation shows the highlighted passage in the original text.",
 "**Bubbles** (/ui/bubbles): create, view and delete bubbles and browse each bubble's knowledge graph.",
 "**Sources** (/ui/sources): add RSS feeds, APIs and documents, and poll a source on demand.",
 "**Unsorted** (/ui/unsorted): assign items that the router could not place in a bubble.",
 "**Settings** (/ui/settings): change the model and retrieval options and test the language-model connection.",
 "**Eval** (/ui/eval): start evaluation runs and inspect their results.",
]),
("p", "The REST API documentation is available at http://127.0.0.1:8000/docs while the server is running."),
("p", "**Running the evaluation and benchmarks.**"),
("code", ["uv run omni eval --snapshot <name> --dataset eval-v2 --split dev",
          "uv run omni eval bench-retrieval --dataset musique --n 300",
          "uv run omni eval bench-ingest --dataset musique --n 50 --corpus slice",
          "uv run omni eval bench-qa --dataset musique --n 50 --snapshot bench-musique-n50-s0"]),
("p", "**Running the tests.**"),
("code", ["uv run pytest                  # unit tests", "uv run pytest -m integration   # needs Docker and Neo4j",
          "uv run pytest -m live          # needs LLM_API_KEY", "uv run ruff check ."]),
]
