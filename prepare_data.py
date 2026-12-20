from akstar.ingest import (load_incidents,load_documents)

from akstar.chunking import chunk_records

import json


def prepare_data():
    incidents = load_incidents("data/incidents.json")
    documents = load_documents("data/docs")

    records= incidents+documents

    chunks=chunk_records(records)

    print(f"Total incidents: {len(incidents)}")
    print(f"Total documents: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    with open("data/processed_chunks.json", "w", encoding="utf-8") as file:
        json.dump(chunks,file,indent=4,ensure_ascii=False)

if __name__ == "__main__":
    prepare_data()