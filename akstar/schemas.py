from pydantic import BaseModel


class RootCause(BaseModel):
    cause:str
    source_ids:list[str]


class TroubleshootingStep(BaseModel):
    action:str
    source_ids:list[str]


class IncidentResponse(BaseModel):
    problem_summary:str
    possible_causes:list[RootCause]
    troubleshooting_steps:list[TroubleshootingStep]
    insufficient_evidence:bool
    clarification_questions:list[str]