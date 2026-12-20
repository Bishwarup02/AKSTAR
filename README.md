# AKSTAR

**AI-powered Knowledge System for Troubleshooting, Analysis and Resolution**

AKSTAR is a retrieval-augmented production support assistant. It is designed to help engineers investigate application errors by combining public technical documentation with synthetic historical incidents. Responses will include possible causes, recommended checks and source citations.



## Setup

Python 3.12 is recommended. The current ingestion utilities use the standard library.

On Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On macOS or Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m unittest discover -s tests -v
```

Run commands from the repository root.

## Ingestion

```python
from akstar.ingest import load_incidents, load_documents

incidents = load_incidents("data/incidents.json")
documents = load_documents("data/docs")
```

Incident records contain an ID, searchable text and metadata. Historical causes and resolutions remain in the source data for lookup after retrieval. Documentation records retain their source URL and topic.

## Planned architecture

1. **Ingestion** prepares records from public documentation and synthetic incidents.
2. **Retrieval** combines ChromaDB semantic search, BM25, reciprocal rank fusion and cross-encoder reranking.
3. **Generation** produces evidence-based incident analysis with citations and uncertainty handling.
4. **Evaluation** compares retrieval configurations and tracks experiments in MLflow.
5. **Application** exposes the pipeline through FastAPI and a Streamlit interface.
6. **Deployment** packages the services with Docker for an AWS deployment.

Screenshot processing with OCR and CLIP is a planned extension. Frameworks and deployment components will be added as implementation progresses.

## Testing

```bash
python -m unittest discover -s tests -v
```

The existing tests cover setup and incident record transformation. Retrieval quality and end-to-end tests will be added with the corresponding features.
