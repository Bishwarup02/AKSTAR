from akstar.vector_store import collection
from akstar.embeddings import embed_texts
from rank_bm25 import BM25Okapi
import numpy as np


def semantic_search(
    query: str,
    top_k: int = 10
) -> list[dict]:

    retrieved_semantic = []

    query_embedding = embed_texts([query])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    ids = results["ids"][0]
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for chunk_id, document_chunk, chunk_metadata, distance in zip(ids, documents, metadatas, distances
    ):
        retrieved_semantic.append({
            "chunk_id": chunk_id,
            "document_chunk": document_chunk,
            "chunk_metadata": chunk_metadata,
            "similarity": 1 - distance
        })

    return retrieved_semantic


def tokenize(text: str) -> list[str]:

    tokenized = text.lower().split()

    return tokenized

def build_bm25_index():
    # Fetch documents
    results = collection.get()

    ids = results["ids"]
    documents = results["documents"]
    metadatas = results["metadatas"]

    # Tokenize documents

    tokenized_documents = []

    for document in documents:
        tokenized_documents.append(tokenize(document))
    
    bm25 = BM25Okapi(tokenized_documents)

    # Return index and associated records
    return bm25,ids,documents,metadatas

bm25,ids,documents,metadatas=build_bm25_index()

def bm25_search(
    query: str,
    top_k: int = 10
) -> list[dict]:

    tokenized_query = tokenize(query)

    
    retrieved_bm25 = []


    scores = bm25.get_scores(tokenized_query)

    top_indices = np.argsort(scores)[::-1][:top_k]

    for i in top_indices:
        if scores[i] <= 0:
            continue
        retrieved_bm25.append({
            "chunk_id": ids[i],
            "document_chunk": documents[i],
            "chunk_metadata": metadatas[i],
            "bm25_score": scores[i]
        })

    return retrieved_bm25



def reciprocal_rank_fusion(
    semantic_results: list[dict],
    bm25_results: list[dict],
    k: int = 60
) -> list[dict]:

    scores={}

    documents={}

    retrieved_document=[]

    for results in [semantic_results,bm25_results]:

        for rank,result in enumerate(results,start=1):
            chunk_id=result["chunk_id"]
            scores[chunk_id]=scores.get(chunk_id,0)+(1/(k+rank))

            if chunk_id not in documents:
                documents[chunk_id] = {}
                
            documents[chunk_id].update(result)

    sorted_ids=sorted(scores, key=scores.get, reverse=True)

    for chunk_id in sorted_ids:
        document=documents[chunk_id]
        document["rrf_score"]=scores[chunk_id]

        retrieved_document.append(document)

    return retrieved_document



def hybrid_search(
    query: str,
    top_k: int = 10
) -> list[dict]:
    # Call semantic search

    semantic_results=semantic_search(query,top_k)

    # Call BM25 search
    bm25_results=bm25_search(query,top_k)

    # Apply RRF
    reciprocal_rank_fusion_results=reciprocal_rank_fusion(semantic_results,bm25_results)


    # Return top_k results
    return reciprocal_rank_fusion_results[:top_k]
