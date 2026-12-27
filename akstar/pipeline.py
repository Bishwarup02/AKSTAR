import re
from ollama import chat
from akstar.schemas import IncidentResponse
from akstar.prompts import SYSTEM_PROMPT, build_user_prompt
from akstar.retrieval import hybrid_search
from akstar.reranker import rerank
from akstar.context import load_incident_lookup, build_context
from akstar.ocr import extract_text_from_image
from typing import BinaryIO


MODEL = "qwen2.5:3b"
TEMPERATURE = 0

incident_lookup = load_incident_lookup("data/incidents.json")


def generate_response(user_prompt: str) -> IncidentResponse:

    response = chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        format=IncidentResponse.model_json_schema(),
        options={
            "temperature": TEMPERATURE,
            "num_ctx": 4096,
            "num_predict": 1024
        }
    )

    return IncidentResponse.model_validate_json(
        response.message.content
    )


def answer_query(query: str, *, debug=False) -> dict:

    candidates = hybrid_search(query)

    ranked = rerank(query, candidates)

    context = build_context(ranked, incident_lookup)

    allowed_ids = []

    for chunk in ranked:

        chunk_id = chunk["chunk_id"]

        if re.search(
            r"\b" + re.escape(chunk_id) + r"\b", context
        ) and chunk_id not in allowed_ids:

            allowed_ids.append(chunk_id)

    if allowed_ids:

        prompt = build_user_prompt(
            query, context, allowed_ids
        )

        result = generate_response(prompt).model_dump()

    else:

        result = IncidentResponse(
            problem_summary="No identifiable evidence.",
            possible_causes=[],
            troubleshooting_steps=[],
            insufficient_evidence=True,
            clarification_questions=[]
        ).model_dump()

    if debug:

        result["review"] = {
            "context": context,
            "allowed_ids": allowed_ids,
            "raw": result.copy()
        }

    return result


def answer_image_query(image_file:BinaryIO,
                       query:str="Please diagnose this image")->dict:

    image_extracted_text = extract_text_from_image(image_file)

    text_image_query=f"User Query:{query}\n\n Extracted Image Text:{image_extracted_text}"

    return answer_query(text_image_query)