from akstar.retrieval import (
    semantic_search,
    bm25_search,
    hybrid_search
)

from akstar.reranker import rerank

queries = [
    "Why is my GPU running out of memory?",
    "HikariPool connection request timed out",
    "Kubernetes pod repeatedly restarting",
    "HTTP 429 from LLM provider",
    "Embedding dimensions do not match"
]

def display_results(method_name, results,score_key):
    # Print method name
    print(method_name)
    for rank,result in enumerate(results):
        # Print rank
        print(rank)
        # Print chunk ID
        print(result["chunk_id"])
        # Print the relevant score
        print(result[score_key])

def compare_retrieval():
    # Loop through queries
    for query in queries:
        # Perform semantic search
        semantic_result=semantic_search(query)
        # Perform BM25 search
        bm25_result=bm25_search(query)
        # Perform hybrid search
        hybrid_result=hybrid_search(query)
        # Perform reranking
        rerank_result=rerank(query,hybrid_result)
        # Display each method's top 5 results
        display_results("semantic_search",semantic_result,"similarity")
        display_results("bm25_search",bm25_result,"bm25_score")
        display_results("hybrid_search",hybrid_result,"rrf_score")
        display_results("rerank",rerank_result,"rerank_score")


if __name__ == "__main__":
    compare_retrieval()