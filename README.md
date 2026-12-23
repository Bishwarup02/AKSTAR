# AKSTAR

**AI-powered Knowledge System for Troubleshooting, Analysis and Resolution**

AKSTAR is a production support assistant in development. The first problem I’m tackling is finding useful evidence for an engineer investigating an application error.

For example, a search for `HikariPool connection request timed out` has a distinctive keyword. A question like “Why is my GPU running out of memory?” might describe the same issue as a document about CUDA memory exhaustion. AKSTAR combines both ways of searching.

## How retrieval works

1. [Prepare the data](prepare_data.py). Load public technical documentation and synthetic incident examples, then split the records into chunks.
2. [Build the index](build_index.py). Embed the chunks and store them with their IDs and metadata in a persistent ChromaDB collection.
3. [Search and combine](akstar/retrieval.py). Run cosine similarity search and BM25 separately. Reciprocal rank fusion combines the two rankings by chunk ID.
4. [Rerank the candidates](akstar/reranker.py). A cross-encoder scores each query and passage together to reorder the shortlist.

## Example

With the Python dependencies installed and the source data in place, run these commands from the repository root to prepare the index.

```bash
python prepare_data.py
python build_index.py
```

Then try a query in Python.
<p align="center">
  <img src="akstar-logo.png" width="250">
</p>

<h1 align="center">AKSTAR</h1>
```python
from akstar.retrieval import hybrid_search
from akstar.reranker import rerank

query = "HikariPool connection request timed out"
candidates = hybrid_search(query, top_k=10)
for rank, chunk in enumerate(rerank(query, candidates, top_k=5), start=1):
    print(rank, chunk["chunk_id"], chunk["document_chunk"][:160])
```

## Project status

The repository contains retrieval and reranking code. The [comparison script](tests/test_retrieval.py) is still in progress. My next step is to check which methods bring the most relevant sources to the top.

The longer-term goal is to suggest possible causes and troubleshooting checks, cite the supporting passages, and flag cases where the evidence is insufficient.
