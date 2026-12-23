import json
import time
import numpy as np
import mlflow

from akstar.retrieval import (
    semantic_search,
    bm25_search,
    hybrid_search
)

from akstar.reranker import rerank

from akstar.evaluation import (
    hit_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank
)

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("AKSTAR-Retrieval")


def evaluate_retrieval(k: int = 5):

    retrieval_depth = 10
    rrf_k = 60

    # Load evaluation dataset
    file_path = "data/eval_dataset.json"

    with open(file_path, "r", encoding="utf-8") as file:
        queries = json.load(file)

    # Initialize metric storage
    metrics = {
        "semantic": {
            "hit_at_1": [],
            "hit": [],
            "precision": [],
            "recall": [],
            "rr": [],
            "latency": []
        },
        "bm25": {
            "hit_at_1": [],
            "hit": [],
            "precision": [],
            "recall": [],
            "rr": [],
            "latency": []
        },
        "hybrid": {
            "hit_at_1": [],
            "hit": [],
            "precision": [],
            "recall": [],
            "rr": [],
            "latency": []
        },
        "reranked": {
            "hit_at_1": [],
            "hit": [],
            "precision": [],
            "recall": [],
            "rr": [],
            "latency": []
        }
    }

    # Loop through queries
    for query in queries:

        if not query["relevant_chunk_ids"]:
            continue

        relevant_ids = query["relevant_chunk_ids"]

        retrieved_chunk_semantic = []
        retrieved_chunk_bm25 = []
        retrieved_chunk_hybrid = []
        retrieved_chunk_reranked = []

       

        start = time.perf_counter()

        semantic_results = semantic_search(
            query["query"],
            top_k=retrieval_depth
        )

        end = time.perf_counter()

        latency_ms_semantic = (end - start) * 1000

        

        start = time.perf_counter()

        bm25_results = bm25_search(
            query["query"],
            top_k=retrieval_depth
        )

        end = time.perf_counter()

        latency_ms_bm25 = (end - start) * 1000

        

        start = time.perf_counter()

        hybrid_results = hybrid_search(
            query["query"],
            top_k=retrieval_depth
        )

        end = time.perf_counter()

        latency_ms_hybrid = (end - start) * 1000

        

        start = time.perf_counter()

        reranked_results = rerank(
            query["query"],
            [result.copy() for result in hybrid_results]
        )

        end = time.perf_counter()

        latency_ms_reranked = (
            latency_ms_hybrid + (end - start) * 1000
        )

        
        for result in semantic_results:
            retrieved_chunk_semantic.append(result["chunk_id"])

        for result in bm25_results:
            retrieved_chunk_bm25.append(result["chunk_id"])

        for result in hybrid_results:
            retrieved_chunk_hybrid.append(result["chunk_id"])

        for result in reranked_results:
            retrieved_chunk_reranked.append(result["chunk_id"])

        

        metrics["semantic"]["hit_at_1"].append(
            hit_at_k(retrieved_chunk_semantic, relevant_ids, 1)
        )

        metrics["semantic"]["hit"].append(
            hit_at_k(retrieved_chunk_semantic, relevant_ids, k)
        )

        metrics["semantic"]["precision"].append(
            precision_at_k(retrieved_chunk_semantic, relevant_ids, k)
        )

        metrics["semantic"]["recall"].append(
            recall_at_k(retrieved_chunk_semantic, relevant_ids, k)
        )

        metrics["semantic"]["rr"].append(
            reciprocal_rank(retrieved_chunk_semantic[:k], relevant_ids)
        )

        metrics["semantic"]["latency"].append(
            latency_ms_semantic
        )

        

        metrics["bm25"]["hit_at_1"].append(
            hit_at_k(retrieved_chunk_bm25, relevant_ids, 1)
        )

        metrics["bm25"]["hit"].append(
            hit_at_k(retrieved_chunk_bm25, relevant_ids, k)
        )

        metrics["bm25"]["precision"].append(
            precision_at_k(retrieved_chunk_bm25, relevant_ids, k)
        )

        metrics["bm25"]["recall"].append(
            recall_at_k(retrieved_chunk_bm25, relevant_ids, k)
        )

        metrics["bm25"]["rr"].append(
            reciprocal_rank(retrieved_chunk_bm25[:k], relevant_ids)
        )

        metrics["bm25"]["latency"].append(
            latency_ms_bm25
        )

        

        metrics["hybrid"]["hit_at_1"].append(
            hit_at_k(retrieved_chunk_hybrid, relevant_ids, 1)
        )

        metrics["hybrid"]["hit"].append(
            hit_at_k(retrieved_chunk_hybrid, relevant_ids, k)
        )

        metrics["hybrid"]["precision"].append(
            precision_at_k(retrieved_chunk_hybrid, relevant_ids, k)
        )

        metrics["hybrid"]["recall"].append(
            recall_at_k(retrieved_chunk_hybrid, relevant_ids, k)
        )

        metrics["hybrid"]["rr"].append(
            reciprocal_rank(retrieved_chunk_hybrid[:k], relevant_ids)
        )

        metrics["hybrid"]["latency"].append(
            latency_ms_hybrid
        )

        

        metrics["reranked"]["hit_at_1"].append(
            hit_at_k(retrieved_chunk_reranked, relevant_ids, 1)
        )

        metrics["reranked"]["hit"].append(
            hit_at_k(retrieved_chunk_reranked, relevant_ids, k)
        )

        metrics["reranked"]["precision"].append(
            precision_at_k(retrieved_chunk_reranked, relevant_ids, k)
        )

        metrics["reranked"]["recall"].append(
            recall_at_k(retrieved_chunk_reranked, relevant_ids, k)
        )

        metrics["reranked"]["rr"].append(
            reciprocal_rank(retrieved_chunk_reranked[:k], relevant_ids)
        )

        metrics["reranked"]["latency"].append(
            latency_ms_reranked
        )

    
    average_metrics = {}

    for method in metrics:

        average_metrics[method] = {}

        for metric in metrics[method]:

            values = metrics[method][metric]

            if values:
                average_metrics[method][metric] = float(np.mean(values))
            else:
                average_metrics[method][metric] = None

    if not metrics["semantic"]["hit"]:
        raise ValueError("No eligible evaluation queries found.")

   

    with mlflow.start_run(run_name="semantic"):

        mlflow.log_param("method", "semantic")
        mlflow.log_param("retrieval_depth", retrieval_depth)
        mlflow.log_param("evaluation_k", k)

        mlflow.log_metric("hit_at_1", average_metrics["semantic"]["hit_at_1"])
        mlflow.log_metric(f"hit_at_{k}", average_metrics["semantic"]["hit"])
        mlflow.log_metric(f"precision_at_{k}", average_metrics["semantic"]["precision"])
        mlflow.log_metric(f"recall_at_{k}", average_metrics["semantic"]["recall"])
        mlflow.log_metric(f"mrr_at_{k}", average_metrics["semantic"]["rr"])
        mlflow.log_metric("latency_ms", average_metrics["semantic"]["latency"])

    

    with mlflow.start_run(run_name="bm25"):

        mlflow.log_param("method", "bm25")
        mlflow.log_param("retrieval_depth", retrieval_depth)
        mlflow.log_param("evaluation_k", k)

        mlflow.log_metric("hit_at_1", average_metrics["bm25"]["hit_at_1"])
        mlflow.log_metric(f"hit_at_{k}", average_metrics["bm25"]["hit"])
        mlflow.log_metric(f"precision_at_{k}", average_metrics["bm25"]["precision"])
        mlflow.log_metric(f"recall_at_{k}", average_metrics["bm25"]["recall"])
        mlflow.log_metric(f"mrr_at_{k}", average_metrics["bm25"]["rr"])
        mlflow.log_metric("latency_ms", average_metrics["bm25"]["latency"])

    

    with mlflow.start_run(run_name="hybrid"):

        mlflow.log_param("method", "hybrid")
        mlflow.log_param("retrieval_depth", retrieval_depth)
        mlflow.log_param("evaluation_k", k)
        mlflow.log_param("rrf_k", rrf_k)

        mlflow.log_metric("hit_at_1", average_metrics["hybrid"]["hit_at_1"])
        mlflow.log_metric(f"hit_at_{k}", average_metrics["hybrid"]["hit"])
        mlflow.log_metric(f"precision_at_{k}", average_metrics["hybrid"]["precision"])
        mlflow.log_metric(f"recall_at_{k}", average_metrics["hybrid"]["recall"])
        mlflow.log_metric(f"mrr_at_{k}", average_metrics["hybrid"]["rr"])
        mlflow.log_metric("latency_ms", average_metrics["hybrid"]["latency"])

   

    with mlflow.start_run(run_name="reranked"):

        mlflow.log_param("method", "reranked")
        mlflow.log_param("retrieval_depth", retrieval_depth)
        mlflow.log_param("evaluation_k", k)
        mlflow.log_param("rrf_k", rrf_k)
        mlflow.log_param("reranking_strategy", "cross_encoder")

        mlflow.log_metric("hit_at_1", average_metrics["reranked"]["hit_at_1"])
        mlflow.log_metric(f"hit_at_{k}", average_metrics["reranked"]["hit"])
        mlflow.log_metric(f"precision_at_{k}", average_metrics["reranked"]["precision"])
        mlflow.log_metric(f"recall_at_{k}", average_metrics["reranked"]["recall"])
        mlflow.log_metric(f"mrr_at_{k}", average_metrics["reranked"]["rr"])
        mlflow.log_metric("latency_ms", average_metrics["reranked"]["latency"])

    # Display results
    print(json.dumps(average_metrics, indent=4))

    return average_metrics


if __name__ == "__main__":
    evaluate_retrieval()