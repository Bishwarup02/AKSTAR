import argparse
import json
import time
from pathlib import Path
from statistics import mean

import mlflow
from akstar.pipeline import MODEL, TEMPERATURE, answer_query


def calculate_topic_coverage(answer_text, expected_topics):
    if not expected_topics:
        return None
    matches = 0
    for topic in expected_topics:
        if topic.lower() in answer_text.lower():
            matches += 1
    return matches / len(expected_topics)


def calculate_abstention_accuracy(expected_abstain, actual_abstain):
    return int(expected_abstain == actual_abstain)


def evaluate_generation(smoke=False):
    data = Path("data")
    queries = json.loads((data / "eval_dataset.json").read_text(encoding="utf-8"))
    filename = "generation_eval_results.json"
    if smoke:
        queries = queries[:2]
        filename = "generation_smoke.json"

    results = []
    scores = []
    coverage_scores = []
    times = []

    for index, row in enumerate(queries, start=1):
        print(f"Processing {index}/{len(queries)}")
        record = {"query_id": row["query_id"], "query": row["query"]}
        try:
            start = time.perf_counter()
            response = answer_query(row["query"], debug=True)
            latency = time.perf_counter() - start

            answer = ""
            for item in response["possible_causes"]:
                answer += item["cause"] + " "
            for item in response["troubleshooting_steps"]:
                answer += item["action"] + " "

            expected = row["expected_abstain"]
            actual = response["insufficient_evidence"]
            score = calculate_abstention_accuracy(expected, actual)
            coverage = None
            if not expected:
                if not row["expected_topics"]:
                    raise ValueError("Missing expected topics")
                coverage = 0.0 if actual else calculate_topic_coverage(
                    answer, row["expected_topics"]
                )
                coverage_scores.append(coverage)

            scores.append(score)
            times.append(latency)
            record.update({
                "response": response,
                "expected_abstain": expected,
                "abstention_correct": score,
                "topic_coverage": coverage,
                "latency_seconds": latency
            })
        except Exception as error:
            record["error"] = str(error)
            print(row["query_id"], error)
        results.append(record)

    metrics = {
        "evaluated_queries": len(scores),
        "failed_queries": len(queries) - len(scores),
        "topic_evaluated_queries": len(coverage_scores)
    }
    if scores:
        metrics["abstention_accuracy"] = mean(scores)
        metrics["average_latency_seconds"] = mean(times)
    if coverage_scores:
        metrics["topic_coverage"] = mean(coverage_scores)

    output = data / filename
    output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metrics, indent=2))

    mlflow.set_tracking_uri("http://127.0.0.1:5000")
    mlflow.set_experiment("AKSTAR-Generation")
    with mlflow.start_run(run_name="smoke" if smoke else "qwen-generation"):
        mlflow.log_params({
            "model": MODEL, "temperature": TEMPERATURE,
            "total_queries": len(queries), "retrieval": "hybrid + rerank"
        })
        mlflow.log_metrics(metrics)
        mlflow.log_artifact(str(output))
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    evaluate_generation(args.smoke)
