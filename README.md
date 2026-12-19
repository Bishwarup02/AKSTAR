# AKSTAR

**Day 1 · Incident ingestion** | 2 of 20 synthetic incidents | No evaluation runs | AWS deployment pending

> Checkout requests are timing out after 30 seconds. What should I check first?

Open [the two cases](data/incidents.json). Both show the same HikariCP error in the same service. In one case connections stay busy after traffic stops. In the other, blocked queries clear when a batch commits. The timeout alone cannot tell us which cause fits a new incident.

AKSTAR will retrieve evidence, suggest likely causes with citations, and ask for missing observations when the evidence is too weak. Use public documentation and fictional data only. Keep company logs, credentials and screenshots out of this project.

## Start here

Open the extracted folder containing this README in your editor. You need Python 3.12. This exercise uses only the standard library.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m unittest tests.test_setup -v
```

**macOS or Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m unittest tests.test_setup -v
```

If Windows cannot find the launcher, check `python --version`. If that reports 3.12, use `python -m venv .venv` instead.

The first command creates a project-specific Python environment. The second runs a test that imports the package and checks the sample data. Calling the environment's Python directly skips the need to activate it. Expect one test and OK. In VS Code, select the interpreter inside .venv if prompted.

## Your one task

Replace the placeholder in [build_incident_record](akstar/ingest.py). The test reads the JSON and passes **one dictionary** at a time. You can assume the fields are present. Return a fresh dictionary with these keys.

| Key | Expected value |
| --- | --- |
| `id` | Original `incident_id`, for example `INC-001` |
| `text` | Values of `title`, `error`, `evidence` in order, separated by a single newline. No labels or extra newline. Preserve internal line breaks. |
| `metadata` | A dictionary with `service` copied from the incident and `source_type` set to `"synthetic_incident"` |

Search will use the observed symptoms. The ID lets us fetch the full case, including its historical cause and fix, after retrieval. This is a baseline we can compare against indexing the full incident. The service lets us narrow a search, and the source type distinguishes fictional incidents from official documentation.

**Small hint** — In Python, `" / ".join(["one", "two"])` produces `"one / two"`. What separator would put each value on its own line?

Run all three tests after your attempt.

- Windows PowerShell — `.\.venv\Scripts\python.exe -m unittest -v`
- macOS or Linux — `.venv/bin/python -m unittest -v`

Before implementation the setup check passes and the two exercise tests report `NotImplementedError`. After implementation, look for three tests and OK. These tests check the record format. They tell us nothing yet about retrieval quality.

## Local version history

The ZIP contains source files only. With Git installed, run `git init -b main` once in the extracted project folder to start a local repository on the main branch. This does not publish anything. The included .gitignore excludes the virtual environment and local secrets.

## Build tracker

| Stage | Status | Checkpoint |
| --- | --- | --- |
| Workspace | Done here | Python 3.12, sample data and a passing setup check |
| Incident record | Your turn | Three tests pass and the function is reviewed |
| Corpus | Pending | 20 synthetic incidents, public sources with URLs, section-aware chunks, stable IDs and source metadata |
| Retrieval | Pending | Sentence Transformers and Chroma text search, BM25, custom reciprocal rank fusion and cross-encoder reranking |
| Evaluation | Pending | Freeze about 25 queries and relevance labels. Compare retrieval variants, rank quality and latency in MLflow. Include ambiguous cases and queries without supporting evidence. |
| Answers | Pending | Check cited IDs and claim support. Show uncertainty and next checks. Use LangChain or LangGraph only if they simplify a concrete step. |
| Screenshots | Pending | OCR feeds text retrieval. CLIP searches a separate image collection. Compare results with OCR alone. |
| Application | Pending | FastAPI serves the retrieval pipeline. Streamlit calls the API. Add end-to-end tests. |
| Release | Pending | Containerize both apps. Choose AWS compute and storage, protect secrets, check costs and logs. Verify a deployed URL from outside the host and test persistence after restart. Document cleanup. |
| Portfolio | Pending | GitHub guide, reproducible measurements, demo and interview walkthrough |

**Interview prompt for this step** — Why keep the incident ID stable if the error message or title changes?

## References

- [Python virtual environments](https://docs.python.org/3.12/library/venv.html) and [unit tests](https://docs.python.org/3.12/library/unittest.html)
- [Python string joining](https://docs.python.org/3.12/library/stdtypes.html#str.join)
- [Chroma records and metadata](https://docs.trychroma.com/docs/collections/add-data)
- [HikariCP configuration](https://github.com/brettwooldridge/HikariCP#frequently-used) explains the timeout. Both incidents are fictional.
