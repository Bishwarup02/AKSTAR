from akstar.pipeline import answer_query
from pprint import pprint

queries = [
    "Why am I getting CUDA out of memory?",
    "HikariPool connection timeout",
    "Why is my Kubernetes pod restarting?",
    "Why am I getting HTTP 429?",
    "Who won the FIFA World Cup?"
]

for query in queries:
    result = answer_query(query)
    pprint(result)