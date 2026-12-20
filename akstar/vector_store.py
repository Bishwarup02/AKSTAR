from akstar.embeddings import embed_texts

import chromadb


client=chromadb.PersistentClient(
    path="data/chroma_db"
)

collection=client.get_or_create_collection(
    name="akstar_knowledge_base",
    embedding_function=None,
    configuration={
        "hnsw":{
            "space":"cosine"
        }
    }
)


def index_chunks(chunks: list[dict]) -> None:
        
    ids=[]
    texts=[]
    metadatas=[]
    for chunk in chunks:
        ids.append(chunk["id"])
        texts.append(chunk["text"])
        metadatas.append(chunk["metadata"] )
        
    embedding =embed_texts(texts) 

    collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embedding
        )