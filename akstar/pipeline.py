import re
from ollama import chat
from akstar.schemas import IncidentResponse
from akstar.prompts import SYSTEM_PROMPT, build_user_prompt
from akstar.retrieval import hybrid_search
from akstar.reranker import rerank
from akstar.context import load_incident_lookup, build_context
from akstar.ocr import extract_text_from_image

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
        options={"temperature": TEMPERATURE, "num_ctx": 4096, "num_predict": 1024}
    )
    return IncidentResponse.model_validate_json(response.message.content)


def filter_claims(items, field, allowed_ids):
    kept = []
    seen = set()
    for item in items:
        text = item[field].strip()
        key = text.casefold()
        if not text or key in seen:
            continue

        valid_ids = []
        for source in item["source_ids"]:
            if source in allowed_ids and source not in valid_ids:
                valid_ids.append(source)

        if valid_ids:
            kept.append({field: text, "source_ids": valid_ids})
            seen.add(key)
    return kept


def validate_citations(raw, allowed_ids):
    result = raw.copy()
    causes = filter_claims(raw["possible_causes"], "cause", allowed_ids)
    steps = filter_claims(raw["troubleshooting_steps"], "action", allowed_ids)

    if raw["insufficient_evidence"] or not (causes or steps):
        result["insufficient_evidence"] = True
        result["problem_summary"] = "Insufficient cited evidence for a reliable answer."
        causes = []
        steps = []

    result["possible_causes"] = causes
    result["troubleshooting_steps"] = steps
    return result


def answer_query(query: str, *, debug=False) -> dict:
    candidates = hybrid_search(query)
    ranked = rerank(query, candidates)
    context = build_context(ranked, incident_lookup)

    allowed_ids = []
    for chunk in ranked:
        chunk_id = chunk["chunk_id"]
        if re.search(r"\b" + re.escape(chunk_id) + r"\b", context) and chunk_id not in allowed_ids:
            allowed_ids.append(chunk_id)

    if allowed_ids:
        prompt = build_user_prompt(query, context, allowed_ids)
        raw = generate_response(prompt).model_dump()
    else:
        raw = IncidentResponse(
            problem_summary="No identifiable evidence.",
            possible_causes=[], troubleshooting_steps=[],
            insufficient_evidence=True, clarification_questions=[]
        ).model_dump()

    result = validate_citations(raw, set(allowed_ids))
    if debug:
        result["review"] = {
            "context": context, "allowed_ids": allowed_ids, "raw": raw
        }
    return result



def answer_image_query(image_path: str):

    extracted_text = extract_text_from_image(image_path)

    if not extracted_text.strip():
        raise ValueError("No text extracted from image")

    return answer_query(extracted_text)