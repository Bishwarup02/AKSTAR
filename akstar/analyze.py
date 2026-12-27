from fastapi import HTTPException

from akstar.schemas import IncidentRequest, IncidentResponse
from akstar.pipeline import answer_query


@app.post("/analyze", response_model=IncidentResponse)
def analyze_incident(request: IncidentRequest):

    # Extract query from request

    # Remove surrounding whitespace

    # Reject whitespace-only input

    # Call answer_query()

    # Return response