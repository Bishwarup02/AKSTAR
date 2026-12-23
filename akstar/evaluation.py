def hit_at_k(
    retrieved_ids: list[str],
    relevant_ids: list[str],
    k: int
) -> int:
    set_retrieved= set(retrieved_ids[:k])
    set_relevant = set(relevant_ids)

    if set_retrieved.intersection(set_relevant):
        return 1

    return 0


def precision_at_k(
    retrieved_ids: list[str],
    relevant_ids: list[str],
    k: int
) -> float:

    if k==0:
        return 0.0
    set_retrieved= set(retrieved_ids[:k])
    set_relevant=set(relevant_ids)
    precision=  len(set_relevant.intersection(set_retrieved))/k

    return precision

def recall_at_k(
    retrieved_ids: list[str],
    relevant_ids: list[str],
    k: int
) -> float:

    

    set_retrieved= set(retrieved_ids[:k])
    set_relevant=set(relevant_ids)

    relevant_retrieved=set_retrieved.intersection(set_relevant)

    if len(relevant_retrieved)==0:
            return 0.0

    recall=len(relevant_retrieved)/len(set_relevant)

    return recall

def reciprocal_rank(
    retrieved_ids: list[str],
    relevant_ids: list[str]
) -> float:
    set_relevant=set(relevant_ids)
    for rank,retrieved in enumerate(retrieved_ids,start=1):
         if retrieved in set_relevant:
              return (1/rank)
    return 0.0


