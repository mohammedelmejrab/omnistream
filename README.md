<div align="center">

# OmniStream RAG

**Real-time, multi-graph retrieval-augmented generation.**

Feeds and documents go in continuously. Cited, merged answers come out.

<p>
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="Neo4j 5.26" src="https://img.shields.io/badge/Neo4j-5.26-018BFF?logo=neo4j&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black">
  <img alt="HTMX" src="https://img.shields.io/badge/HTMX-3366CC?logo=htmx&logoColor=white">
  <img alt="Package manager: uv" src="https://img.shields.io/badge/package%20manager-uv-DE5FE9">
</p>

</div>

---

## Overview

OmniStream continuously ingests RSS feeds, APIs and uploaded documents into separate
knowledge graphs called **bubbles**, one per domain (for example News, Finance and
Research). When a question comes in, an orchestrator picks the relevant bubbles, runs
one subagent per bubble, and merges their findings into a single cited answer.

For the design rationale see [`omnistream-rag.md`](omnistream-rag.md). For the full
specification see [`omnistream-rag-specification.md`](omnistream-rag-specification.md).

## Key Features

| Feature | What it does |
|---|---|
| **Bubbles** | One knowledge graph per domain. Seeded with News, Finance and Research. |
| **Continuous ingestion** | Polls RSS and API sources on a schedule, with backoff on failures, and accepts uploaded documents. |
| **Normalisation and dedupe** | Items are normalised and deduplicated at intake before they reach a bubble. |
| **Query routing** | Selects the bubbles relevant to a question. |
| **Orchestrated subagents** | One subagent per bubble runs in parallel, then the orchestrator merges the results. |
| **Hybrid retrieval** | Classic, sparse, hybrid and graph retrieval, combined with Reciprocal Rank Fusion. |
| **Cited answers** | Every merged answer carries citations back to its sources. |
| **Own graph retrieval** | Passage-anchored seeding, 2-hop expansion, PageRank and weighted RRF, with an optional local cross-encoder reranker. |
| **Alias merging** | Abbreviations and aliases (for example "WHO" and "World Health Organization") are linked at ingestion; existing graphs can be merged and reverted with a manifest. |
| **Local embeddings** | `BAAI/bge-large-en-v1.5` (1024-dim) runs locally (CUDA, Apple Silicon or CPU); no embedding API is needed. |
| **Multi-hop benchmarks** | Loaders and EM/F1 + passage Recall@k scoring for MuSiQue, 2WikiMultiHopQA and HotpotQA (HippoRAG 2 subsets). |
| ⏳ **Per-bubble half-life** | Each bubble has its own half-life setting (seeded at 3, 30 and 365 days). |
| **Snapshot replay** | Record a snapshot and re-inject it through intake for repeatable runs. |
| **Evaluation harness** | LLM-judge evaluation runs, plus a real-data corpus builder. |
| **Web UI and HTTP API** | A React web app (chat, sources, graph explorer, retrieval traces, settings) plus the original Jinja2 + HTMX pages, on a FastAPI backend. |

## Architecture

```mermaid
flowchart LR
    subgraph Sources
        A[RSS / API feeds]
        B[Uploaded documents]
    end

    A --> C[Ingest pipeline<br/>normalise + dedupe]
    B --> C

    subgraph Bubbles
        D1[News]
        D2[Finance]
        D3[Research]
    end

    C --> D1
    C --> D2
    C --> D3

    Q[User question] --> R[Query router]
    R -- selects bubbles --> O[Orchestrator]
    O -. one subagent per selected bubble, in parallel .-> D1
    O -.-> D2
    O -.-> D3
    D1 --> M[Merge + join via shared entities]
    D2 --> M
    D3 --> M
    M --> ANS[Cited answer]
```

## Results

Benchmark results (multi-hop QA vs. published HippoRAG) are in [`docs/RESULTS.md`](docs/RESULTS.md).

## Requirements

| Requirement | Notes |
|---|---|
| **Python 3.12** | Pinned in `.python-version`. Managed with [uv](https://docs.astral.sh/uv/). |
| **uv** | Installs dependencies and runs the `omni` CLI. |
| **Docker** | Runs Neo4j 5.26 through `docker-compose.yml`. |
| **Node.js 20.19+ and npm** | Builds the React web app in `web/` (Vite 8). |
| **OpenAI-compatible LLM endpoint** | DeepSeek by default (`https://api.deepseek.com/v1`). |

## Quick start

From a fresh clone, in the repository root:

```bash
cp .env.example .env                      # set LLM_API_KEY, LLM_MODEL and NEO4J_PASSWORD
uv sync                                   # creates .venv and installs Python dependencies
docker compose up -d                      # starts Neo4j 5.26 on ports 7474 / 7687
(cd web && npm install && npm run build)  # builds the React app into web/dist
uv run omni seed                          # creates the default bubbles and sources
uv run omni serve                         # API + UI on http://127.0.0.1:8000
```

Then open **<http://127.0.0.1:8000/app>**.

> [!IMPORTANT]
> `omni serve` connects to Neo4j and creates the LLM client at startup. It exits with an
> error if Neo4j is not running or if `LLM_API_KEY` is empty (the error mentions
> `OPENAI_API_KEY`; set `LLM_API_KEY` in `.env`, not `OPENAI_API_KEY`).

> [!NOTE]
> The first start downloads the embedding model `BAAI/bge-large-en-v1.5` (about 1.3 GB)
> from Hugging Face, so it can take a few minutes. Later starts use the local cache.
> Set `OMNI_EMBEDDING_DEVICE` (`cuda`, `mps` or `cpu`) to choose the device explicitly.

> [!NOTE]
> `web/dist` is not committed. If `/app` shows "The web app is not built", run
> `npm run build` in `web/` and reload. Rebuild after pulling frontend changes.

<details>
<summary><b>Environment variables</b></summary>

| Variable | Purpose |
|---|---|
| `LLM_BASE_URL` | OpenAI-compatible endpoint (default `https://api.deepseek.com/v1`) |
| `LLM_API_KEY` | API key for the LLM endpoint |
| `LLM_MODEL` | Model used for extraction and answering |
| `JUDGE_MODEL` | Model used by the evaluation judge |
| `NEO4J_URI` / `NEO4J_USER` / `NEO4J_PASSWORD` | Neo4j connection. The password is required by `docker-compose.yml`. |
| `OMNI_ALLOWED_HOSTS` | Extra hosts allowed when serving beyond localhost (comma-separated) |
| `FINNHUB_API_KEY` | Optional. Enables the Finnhub source when seeding. |

</details>

## Usage

The `omni` CLI is the entry point:

```bash
uv run omni seed                  # create the default bubbles and sources
uv run omni serve                 # start API + UI at http://127.0.0.1:8000
uv run omni replay <snapshot>     # re-inject a recorded snapshot through intake
uv run omni eval --snapshot <name> --dataset eval-v2 --split dev
uv run omni realdata collect --name real-v2   # build the real-data corpus

# multi-hop benchmarks (data from the HippoRAG 2 release under data/bench/hipporag)
uv run omni eval bench-retrieval --dataset musique --n 300            # retrieval-only check, no LLM
uv run omni eval bench-ingest --dataset musique --n 50 --corpus slice  # build the benchmark graph
uv run omni eval bench-qa --dataset musique --n 50 --snapshot bench-musique-n50-s0
```

<details>
<summary><b>Command notes</b></summary>

| Command | Notes |
|---|---|
| `omni seed` | Idempotent. Skips the Finnhub source with a warning unless `FINNHUB_API_KEY` is set. |
| `omni serve` | Needs Neo4j and `LLM_API_KEY`. Binds to `127.0.0.1:8000` by default. Use `--host` and `--port` to change this. Set `OMNI_ALLOWED_HOSTS` to serve beyond localhost. |
| `omni replay <snapshot>` | Re-injects a recorded snapshot in polled order. |
| `omni eval` | Requires `--snapshot`. `--dataset` accepts `eval-v1`, `eval-v2` or `real-v2`. |
| `omni realdata collect` | Requires `--name`. Optional `--since` and `--until`. |
| `omni eval bench-ingest` | Resumable. `--limit-passages N` for a cost probe, `--dry-run` for counts only. |
| `omni eval bench-qa` | Scores closed_book, external, classic, graphiti, own and own+subagents. `--limit-questions N` then `--resume` to extend. |

</details>

### Web app (React)

The main interface. `uv run omni serve` serves the built app from `web/dist` under `/app`
(build it first, see [Quick start](#quick-start)).

| Page | Purpose |
|---|---|
| [`/app`](http://127.0.0.1:8000/app) | Start a new chat |
| `/app/chat/:id`, [`/app/chats`](http://127.0.0.1:8000/app/chats) | A conversation with cited answers; list of past chats |
| [`/app/sources`](http://127.0.0.1:8000/app/sources) | Manage sources and uploads |
| [`/app/graph`](http://127.0.0.1:8000/app/graph) | Explore bubble graphs |
| `/app/trace/:runId` | Step-by-step retrieval trace for an answer |
| [`/app/settings`](http://127.0.0.1:8000/app/settings) | Configure and test the LLM connection |

**Frontend development.** Run the backend and the Vite dev server side by side. Vite serves
the app with hot reload on <http://localhost:5173/app/> and proxies `/api` to the backend
(override the target with `OMNISTREAM_API`).

```bash
uv run omni serve                 # terminal 1
cd web && npm run dev             # terminal 2
```

Frontend checks:

```bash
cd web
npm run typecheck
npm test                          # Vitest unit tests
npx playwright test               # end-to-end tests (build first)
```

### Classic pages (Jinja2 + HTMX)

The original server-rendered pages are still served by `omni serve` and need no build step.

| Page | Purpose |
|---|---|
| [`/ui/ask`](http://127.0.0.1:8000/ui/ask) | Ask a question and get a cited answer |
| [`/ui/bubbles`](http://127.0.0.1:8000/ui/bubbles) | Browse bubbles and their graphs |
| `/ui/sources`, `/ui/unsorted` | Manage sources and assign unsorted items |
| [`/ui/settings`](http://127.0.0.1:8000/ui/settings) | Configure and test the LLM connection |
| [`/ui/eval`](http://127.0.0.1:8000/ui/eval) | Start and inspect evaluation runs |

## HTTP API

The main endpoints are listed below. Interactive OpenAPI docs are served at
[`/docs`](http://127.0.0.1:8000/docs) while the server is running.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/query` | Ask a question across bubbles |
| `GET` `POST` `DELETE` | `/bubbles` | List, create or delete bubbles |
| `GET` `POST` | `/sources` | List or create sources |
| `POST` | `/sources/{id}/poll` | Poll a source now |
| `POST` | `/documents` | Upload a document for ingestion |
| `GET` | `/items` | List ingested items |
| `POST` | `/items/{id}/assign` | Assign an item to a bubble |
| `GET` `POST` | `/eval/runs` | List or start evaluation runs |
| `GET` `PUT` | `/settings` | Read or update settings |

<details>
<summary>All routes</summary>

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/bubbles/{id}` | Get one bubble |
| `GET` | `/bubbles/map` | Bubble map |
| `GET` | `/bubbles/{id}/graph` | A bubble's graph |
| `GET` | `/bubbles/{id}/counts` | A bubble's counts |
| `PATCH` | `/sources/{id}` | Update a source |
| `GET` | `/items/{id}/text` | Plain text of an item |
| `POST` | `/settings/test` | Test the LLM connection |
| `GET` | `/eval/runs/{id}` | One evaluation run |
| `GET` | `/eval/runs/{id}/csv` | Evaluation run as CSV |

</details>

## Project layout

```
src/omnistream/
├── sources/     RSS, API and document connectors, snapshot replay
├── ingest/      intake, normalisation, dedupe, queue, scheduler, pipeline
├── graph/       Graphiti/Neo4j stores, grounding, entity linking, chunks
├── db/          SQL repository and tables
├── router/      bubble catalogue and query routing
├── agents/      orchestrator, per-bubble subagents and their tools
├── retrieval/   classic, sparse, hybrid and graph retrieval, fusion, citations
├── api/         FastAPI application
├── ui/          Jinja2 + HTMX pages (classic interface)
├── eval/        datasets, LLM judge, metrics, calibration, real-data corpus
└── cli.py       `omni` command
web/             React + Vite web app (built into web/dist, served at /app)
scripts/         fixture recording, reasoning checks, real-data tooling
tests/           unit, integration (Docker/Neo4j) and live (LLM) tests
docs/            evaluation results, real-data reports, diagnostics, plans
```

## Testing

```bash
uv run pytest                     # unit tests (default)
uv run pytest -m integration      # needs Docker / Neo4j
uv run pytest -m live             # needs LLM_API_KEY
uv run ruff check .
```

> [!NOTE]
> Some unit tests in [`tests/unit/test_real_question_repairs.py`](tests/unit/test_real_question_repairs.py)
> read the real-data corpus under `data/`, which is gitignored. Build it with
> `omni realdata collect` (see [`scripts/realdata/README.md`](scripts/realdata/README.md))
> or those tests will fail with `FileNotFoundError`.

## Documentation

| Document | Contents |
|---|---|
| [`omnistream-rag.md`](omnistream-rag.md) | Goals, concepts, architecture, design decisions |
| [`omnistream-rag-specification.md`](omnistream-rag-specification.md) | Full specification |
| [`docs/RESULTS.md`](docs/RESULTS.md) | Benchmark results |
| [`docs/IMPROVEMENT_LOG.md`](docs/IMPROVEMENT_LOG.md) | Running log of improvements |
| [`docs/llm-reasoning.md`](docs/llm-reasoning.md) | How LLM reasoning is used |
| [`docs/eval/`](docs/eval/) | Evaluation runs and results |
| [`docs/realdata/`](docs/realdata/) | Real-data corpus quality, validation and cost reports |
| [`docs/diagnostics/`](docs/diagnostics/) | Evaluation diagnoses and fixes |
| [`docs/superpowers/plans/`](docs/superpowers/plans/) | Implementation plans |

## Contributors

| Contributor | Areas |
|---|---|
| **HF5478 (Hocine)** | Sources, ingestion pipeline, storage, routing, API |
| **Mohammed Elmejrab** | Retrieval, agents, evaluation |
| **Omar** | Graph |
