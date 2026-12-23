import json

def load_incident_lookup(file_path: str) -> dict:

    with open(file_path,"r",encoding="utf-8") as file:
        records=json.load(file)

    contexts={}

    for record in records:
        contexts[record["incident_id"]]={
                "root_cause":record["root_cause"],
                "resolution":record["resolution"]
            }

    return contexts


def build_context(
    results: list[dict],
    incident_lookup: dict
) -> str:
    context_part=[]

    

    for result in results:
        chunk_id=result["chunk_id"]
        document_chunk=result["document_chunk"]
        chunk_metadata=result["chunk_metadata"]

        source_type=chunk_metadata["source_type"]
        parent_id = chunk_metadata["parent_id"]
        
        
        if source_type =="synthetic_incident":
            service=chunk_metadata["service"]
            context_part.append(f"""[{chunk_id}]
            Source Type: Synthetic Incident
            Service:{service}
            Content: {document_chunk}
            Historical Root Cause: {incident_lookup[parent_id]["root_cause"]}
            Historical Resolution: {incident_lookup[parent_id]["resolution"]}
            """)
        elif source_type == "documentation":
            context_part.append(f"""[{chunk_id}]
                        Source Type: Documentation
                        Content: {document_chunk}
                        Topic: {chunk_metadata["topic"]}
                        Source URL: {chunk_metadata["source_url"]}
                        """)
    


    return "\n\n".join (context_part)
