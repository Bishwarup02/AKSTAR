# AKSTAR

<p align="center"><img src="data/logo/akstar-loading.svg" width="250" alt="AKSTAR logo"></p>

*************************AI-powered Knowledge System for Troubleshooting, Analysis and Resolution*************************

AKSTAR is a production support assistant in development. It searches technical documentation and example incidents for evidence, then uses a local language model to suggest possible causes and troubleshooting steps. It also accepts screenshots containing error messages and extracts their text with OCR.

## How it works

1. `prepare_data.py` loads the documentation and synthetic incidents in `data/` and splits them into chunks.
2. `build_index.py` embeds the chunks and stores them in a persistent ChromaDB collection.
3. AKSTAR combines semantic search and BM25 rankings, then reranks the candidates with a cross-encoder.
4. The pipeline supplies the retrieved context to Ollama and returns a structured response with source IDs and an insufficient-evidence flag.

## Setup

Run commands from the repository root. Install Python and [Ollama](https://ollama.com/), then install the Python dependencies:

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

Re-run both commands after changing the source documents or incidents. The index is stored in `data/chroma_db/`. Indexing upserts chunks; if source records or chunk IDs were removed, remove the old index before rebuilding to avoid retaining stale chunks.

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

Enter an incident description, upload a PNG or JPEG screenshot up to 5 MB, or provide both. The interface displays the analysis, source IDs, and any clarification questions. It connects to `http://127.0.0.1:8000` by default; set the `API_URL` environment variable before launching Streamlit to use another API address.

## Evaluation and tests

The evaluation scripts use `data/eval_dataset.json` and log results to an MLflow server at `http://127.0.0.1:5000`. Start the server in a separate terminal:

```bash
mlflow server --host 127.0.0.1 --port 5000
```

With the index prepared and Ollama running, evaluate retrieval or generation:

```bash
python evaluate_retrieval.py
python evaluate_generation.py --smoke
python evaluate_generation.py
```

Retrieval evaluation compares semantic, BM25, hybrid, and reranked results. Generation evaluation measures abstention accuracy, topic coverage, and latency; `--smoke` runs the first two examples. Generation results are written to `data/generation_smoke.json` or `data/generation_eval_results.json`.

Run the test suite from the repository root:

```bash
python -m pytest
```

## Project status

AKSTAR is under development. The included data covers selected technical topics and synthetic incidents; retrieval quality and generated diagnoses still need evaluation. Treat its suggestions as starting points for investigation and verify them against the cited evidence.
