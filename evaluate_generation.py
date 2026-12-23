from akstar.pipeline import answer_query

def calculate_topic_coverage(
    answer_text: str,
    expected_topics: list[str]
) -> float:

    if not expected_topics:
        return 0.0

    answer_text = answer_text.lower()
    coverage = 0

    for topic in expected_topics:
        if topic.lower() in answer_text:
            coverage += 1

    return coverage / len(expected_topics)