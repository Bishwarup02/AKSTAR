from akstar.evaluation import hit_at_k, precision_at_k, recall_at_k, reciprocal_rank

retrieved_ids = ["a", "b", "c", "d", "e"]
relevant_ids = ["b", "d"]

assert hit_at_k(retrieved_ids, relevant_ids, 1) == 0
assert hit_at_k(retrieved_ids, relevant_ids, 5) == 1
assert precision_at_k(retrieved_ids, relevant_ids, 5) == 0.4
assert recall_at_k(retrieved_ids, relevant_ids, 5) == 1.0
assert reciprocal_rank(retrieved_ids, relevant_ids) == 0.5

print("All metric tests passed")
