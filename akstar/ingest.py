"""Prepare historical incidents for retrieval."""

import json
from pathlib import Path


def build_incident_record(incident: dict[str, str]) -> dict[str, object]:
    """Make one search record from one already-parsed synthetic incident.

    Return exactly three keys.
    - id is the original incident_id.
    - text contains title, error, and evidence in that order. Place one newline
      between fields. Preserve the original characters. Do not add labels.
    - metadata contains service and source_type. Use "synthetic_incident"
      as the source_type.

    The input is a valid dictionary. Leave it unchanged. No file reads here.
    """
    incident_id=incident["incident_id"]

    title=incident["title"]
    error=incident["error"]
    evidence=incident["evidence"]
    
    text = f"{title}\n{error}\n{evidence}"

    metadata={
        "service":incident["service"],
        "source_type":"synthetic_incident"
    }

    return {
        "id":incident_id,
        "text":text,
        "metadata":metadata
    }


def load_incidents(file_path: str) -> list[dict[str, object]]:
    
    records=[]

    with open(file_path,"r",encoding="utf-8") as file:
      incidents=json.load(file)

      for incident in incidents:
         record=build_incident_record(incident)
         records.append(record)
    return records



def build_document_record(document: dict[str, str]) -> dict[str, object]:

    document_id=document["document_id"]

    title=document["title"]
    content=document["content"]

    text="\n".join([title,content])

    source_url=document["source_url"]
    topic=document["topic"]
    
    metadata={
      "source_type": "documentation",
      "source_url":source_url,
      "topic":topic
    }
    return {
       "id":document_id,
       "text":text,
       "metadata":metadata
    }

def load_documents(directory: str) -> list[dict[str, object]]:

      documents=[]

      for file_path in Path(documents).glob("*.json"):
          with open(file_path, "r", encoding="utf-8") as file:
             docx=json.load(file)
      document=build_document_record(docx)
      documents.append(document)
          
      return documents
                