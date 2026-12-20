from akstar.vector_store import index_chunks

import json

def build_index():
    with open("data/processed_chunks.json","r",encoding="utf-8") as file:
        chunks=json.load(file)

    index_chunks(chunks)

    print(f"{len(chunks)} Chunks Inserted.")


if __name__ == "__main__":
    build_index()