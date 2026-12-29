# AKSTAR

<p align="center"><img src="data/logo/akstar-loading.svg" width="250" alt="AKSTAR logo"></p>

<p align="center">AI-powered Knowledge System for Troubleshooting, Analysis and Resolution</p>


AKSTAR helps production support engineers investigate application failures. Paste logs, upload an error screenshot, or combine both. The assistant returns possible causes, troubleshooting steps and source IDs for review. It runs Qwen 2.5 3B through Ollama and was deployed on AWS EC2 for a private demo.

[Architecture](#architecture) · [Docker quickstart](#docker-quickstart) · [Python setup](#python-setup) · [API](#run-the-api) · [Evaluation](#evaluation-and-tests) · [AWS deployment](#aws-deployment)

## Example investigation

> Checkout times out after repeated payment cancellations. Active JDBC connections stay high after requests stop. Database sessions are idle and no queries are blocked.

In the EC2 demo, AKSTAR cited **INC-001_0** first. In that incident, a cancellation handler returned before closing a JDBC connection. Inspect the early-return paths and check whether connections return to the pool after cancellation. Java's `try-with-resources` can ensure cleanup.

The answer also cited **INC-002_0**, where an inventory job held row locks. The current report contains no blocked queries, so the connection leak is the stronger lead. Check for lock waits before changing the batch job.

## Architecture

```mermaid
flowchart TD
    UI["Streamlit"] --> API["FastAPI"]
    API -->|Screenshot| OCR["Tesseract OCR"]
    API -->|Logs or question| Q["Query text"]
    OCR -->|Extracted text plus optional question| Q
    Q --> V["MiniLM embeddings and ChromaDB"]
    Q --> B["BM25 keyword search"]
    V --> F["Reciprocal rank fusion"]
    B --> F
    F --> R["Cross-encoder reranking"]
    R --> C["Evidence and source IDs"]
    C --> L["Qwen 2.5 3B via Ollama"]
    L --> P["Pydantic response for the UI"]
```

- **Indexing** — [Prepare the data](prepare_data.py) from 20 synthetic incidents and 11 technical documents. The recursive splitter targets 800 characters with up to 150 characters of overlap. The demo produced 31 chunks. [Build the index](build_index.py) with normalized `all-MiniLM-L6-v2` embeddings. BM25 loads the indexed text at startup.
- **Retrieval** — [Hybrid search](akstar/retrieval.py) combines exact token matches with semantic similarity. Each ranked list contributes `1 / (60 + rank)` per chunk, starting at rank 1. This avoids comparing raw BM25 scores with vector similarities.
- **Reranking** — The [cross-encoder](akstar/reranker.py) scores query–chunk pairs from the top 10 fused candidates and keeps up to five. It can reorder candidates but cannot recover a missed incident.
- **Generation** — The [pipeline](akstar/pipeline.py) supplies evidence and allowed IDs to Qwen, then parses the response with Pydantic. The schema checks structure. It does not establish that each ID belongs to the retrieved set or that a source supports the claim. Review recommendations before acting.
- **Screenshots** — OCR reads visible text. Charts, icons and layout are outside the scope of this pipeline.

## Docker quickstart

From a fresh checkout, use Python 3.12 in a virtual environment and Docker Compose v2. Run from the repository root. This example runs all three services on one machine, including Linux hosts without a separate Ollama installation.

```bash
python -m pip install langchain-text-splitters
python prepare_data.py
docker build -t akstar-backend:v1 -f Dockerfile.backend .
docker build -t akstar-frontend:v1 -f Dockerfile.frontend .
```

The backend image copies the generated `data/processed_chunks.json`. Create `compose.override.yaml` beside [compose.yaml](compose.yaml) to use a containerized Ollama service. The base configuration alone expects Ollama on the Docker Desktop host.

```yaml
services:
  backend:
    environment:
      OLLAMA_HOST: http://ollama:11434
    depends_on:
      - ollama
  ollama:
    image: ollama/ollama
    volumes:
      - ollama_data:/root/.ollama
volumes:
  ollama_data:
```

Start Ollama, download Qwen and populate ChromaDB before the API loads BM25.

```bash
docker compose up -d ollama
docker compose exec ollama ollama pull qwen2.5:3b
docker compose run --rm backend python build_index.py
docker compose up -d
docker compose ps
```

Allow time for the first model downloads. Open [Streamlit](http://127.0.0.1:8502) or [API docs](http://127.0.0.1:8001/docs). If the API is still loading, check `docker compose logs --tail=50 backend`. Use `docker compose stop` to pause the services. Named volumes retain the index, model cache and Ollama weights.

## Python setup

For a native setup, install Python 3.12 and [Ollama](https://ollama.com/). Run these commands from the repository root.

```bash
pip install fastapi uvicorn python-multipart pydantic ollama pillow pytesseract sentence-transformers chromadb rank-bm25 langchain-text-splitters numpy
```

For the Streamlit page, evaluation scripts, and tests, also install:

```bash
pip install streamlit requests mlflow pytest
```

Pull the model and make sure Ollama is running:

```bash
ollama pull qwen2.5:3b
```

For image analysis, install the [Tesseract OCR engine](https://github.com/tesseract-ocr/tesseract) and ensure the `tesseract` executable is available on your PATH. The embedding and reranking models download on first use.

Prepare the data and build the index:

```bash
python prepare_data.py
python build_index.py
```

Re-run both commands after changing the source documents or incidents. The index is stored in `data/chroma_db/`. Indexing upserts chunks. If source records or chunk IDs were removed, remove the old index before rebuilding to avoid retaining stale chunks.

## Run the API

```bash
uvicorn akstar.api:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation. The API provides:

- `GET /health` to check the service.
- `POST /analyze` to analyze a JSON request such as `{"query": "HikariPool connection request timed out"}`.
- `POST /analyze-image` to upload a PNG or JPEG as multipart form field `file`, with an optional `query` field. Images are limited to 5 MB.

For example:

```bash
curl -X POST http://127.0.0.1:8000/analyze -H "Content-Type: application/json" -d '{"query":"HikariPool connection request timed out"}'
```

Responses include a problem summary, possible causes and troubleshooting steps with source IDs, an insufficient-evidence flag, and any clarification questions.

## Streamlit page

Start the API first, then run the interface in a separate terminal:

```bash
streamlit run app.py
```

Enter an incident description, upload a PNG or JPEG screenshot up to 5 MB, or provide both. The interface displays the analysis, source IDs, and any clarification questions. It connects to `http://127.0.0.1:8000` by default. Set the `API_URL` environment variable before launching Streamlit to use another API address.

## Evaluation and tests

The [25-query dataset](data/eval_dataset.json) is a small benchmark for this corpus. Retrieval runs track Hit@1, Hit@5, Precision@5, Recall@5 and MRR@5. Topic coverage checks case-insensitive substrings. It can miss paraphrases and reward a keyword in an incorrect explanation.

The evaluation scripts use `data/eval_dataset.json` and log results to an MLflow server at `http://127.0.0.1:5000`. Start the server in a separate terminal:

```bash
mlflow server --host 127.0.0.1 --port 5000
```

With the index prepared and Ollama running, evaluate retrieval or generation using the Python setup above. The scripts use the local Python index and Ollama service.

```bash
python evaluate_retrieval.py
python evaluate_generation.py --smoke
python evaluate_generation.py
```

Retrieval evaluation compares semantic, BM25, hybrid, and reranked results. Generation evaluation measures abstention accuracy, topic coverage, and latency. `--smoke` runs the first two examples. Generation results are written to `data/generation_smoke.json` or `data/generation_eval_results.json`.

Run the test suite from the repository root:

```bash
python -m pytest
```

## AWS deployment

The demo ran on one Ubuntu 24.04 EC2 instance in Mumbai with 2 vCPUs, 8 GiB RAM and a 30 GiB gp3 disk. One host kept CPU inference, the API and the UI together for a short demo. It is a single point of failure. The deployment has no automatic scaling or failover.

Use the Docker quickstart on EC2. The demo restricted SSH to the operator's IP and bound the application ports to the server's loopback interface. From the client machine, forward a local port through SSH using your own key path and current instance address.

```bash
ssh -N -L 127.0.0.1:8503:127.0.0.1:8502 -i /path/to/key.pem ubuntu@YOUR_EC2_HOST
```

Keep the tunnel open and visit [the private demo](http://127.0.0.1:8503). The browser connects through SSH while inference runs on EC2. Closing the tunnel leaves the instance running. Stop the instance after the demo and account for retained EBS storage.
