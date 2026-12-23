from ollama import chat
from akstar.schemas import IncidentResponse
from akstar.prompts import SYSTEM_PROMPT

from akstar.retrieval import hybrid_search
from akstar.reranker import rerank
from akstar.context import (
    load_incident_lookup,
    build_context
)
from akstar.prompts import build_user_prompt


def generate_response(user_prompt: str) -> IncidentResponse:

    response = chat(
        model="qwen2.5:3b",

        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        format=IncidentResponse.model_json_schema(),

        options={
            "temperature": 0,
            "num_ctx": 4096,
            "num_predict": 1024
        }
    )
    print("Raw response:", response.message.content)
    print("Stop reason:", response.done_reason)
    print("Input tokens:", response.prompt_eval_count)
    print("Output tokens:", response.eval_count)

    result=IncidentResponse.model_validate_json(
        response.message.content
        )

    return result

incident_lookup = load_incident_lookup(
        "data/incidents.json"
        )
def answer_query(query: str) -> dict:

    hybrid_search_result=hybrid_search(query)

   
    rerankered_result=rerank(query,hybrid_search_result)

   

    
    context=build_context(rerankered_result,incident_lookup)

   
    user_prompt=build_user_prompt(query,context)

    
    response=generate_response(user_prompt)

   
    return response.model_dump()