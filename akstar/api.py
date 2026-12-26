from fastapi import FastAPI

app=FastAPI(
    title="Akstar-api",
    description="AI-powered Knowledge System for Troubleshooting, Analysis and Resolution",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "application":"Akstar"
    }