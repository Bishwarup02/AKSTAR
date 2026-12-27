from fastapi import FastAPI, HTTPException, UploadFile, File, Form

from PIL import UnidentifiedImageError

from akstar.pipeline import answer_query, answer_image_query

from akstar.schemas import IncidentRequest, IncidentResponse

app=FastAPI(
    title="akstar-api",
    description="AI-powered Knowledge System for Troubleshooting, Analysis and Resolution",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "application":"Akstar"
    }


@app.post("/analyze", response_model=IncidentResponse)
def analyze_incident(request: IncidentRequest):
    
    prompt=request.query

    
    prompt=prompt.strip()

    
    if not prompt:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    
    response=answer_query(prompt)

    
    return response


@app.post("/analyze-image",response_model=IncidentResponse)
def analyze_image(
    file: UploadFile = File(...),
    query: str = Form("Please diagnose this image")):

    

    # Define allowed image types
    allowed=["image/png","image/jpeg","image/jpg"]

    if file.content_type not in allowed:
        raise HTTPException(
            status_code=415,
            detail="Unsupported image type"
        )

    # Reject files larger than 5 MB
    if file.size is not None and file.size > 5 * 1024 * 1024:
        raise HTTPException(
        status_code=413,
        detail="Image too Large"
        )

    try:
        response=answer_image_query(file.file,query)

    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image"
        )

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image or no readable text detected"
        )

    return response