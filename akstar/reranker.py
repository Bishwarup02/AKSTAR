import numpy as np

from sentence_transformers import CrossEncoder

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L6-v2"
)

def rerank(query: str,results: list[dict], top_k: int = 5) -> list[dict]:

    pairs=[]

    document=[]
    
    for result in results:
        pairs.append([query,result["document_chunk"]])

    scores=reranker.predict(pairs)

    sorted_indexs=np.argsort(scores)[::-1][:top_k]

    for index in sorted_indexs:
        document.append({
        **results[index],
        "rerank_score": scores[index]
    })

    return document