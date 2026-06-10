"""
api.py
------
FastAPI backend for the Log Classifier.

Endpoints:
  POST /classify        → classify a single log message
  POST /classify/batch  → classify multiple logs at once
  GET  /health          → check if server is running
  GET  /categories      → list all supported categories
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import classify_log

# --- App setup ---
app = FastAPI(
    title="Log Classifier API",
    description="Hybrid log classifier using Regex + LLM",
    version="1.0.0",
)

# Allow frontend (Streamlit) to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Request / Response models ---
class LogRequest(BaseModel):
    log: str

class BatchRequest(BaseModel):
    logs: List[str]

class ClassifyResponse(BaseModel):
    log: str
    label: str
    method: str
    confidence: str
    reasoning: str = ""


# --- Endpoints ---

@app.get("/health")
def health():
    """Check if the API is running."""
    return {"status": "ok", "message": "Log Classifier API is running ✅"}


@app.get("/categories")
def get_categories():
    """Return all supported log categories."""
    return {
        "categories": [
            "Security Alert",
            "Resource Usage",
            "Workflow Error",
            "Bug/Exception",
            "General Info",
        ]
    }


@app.post("/classify", response_model=ClassifyResponse)
def classify(request: LogRequest):
    """
    Classify a single log message.

    Example body:
        {"log": "Multiple login failures on user account 1234"}
    """
    if not request.log.strip():
        raise HTTPException(status_code=400, detail="Log message cannot be empty")

    result = classify_log(request.log)

    return ClassifyResponse(
        log=request.log,
        label=result.get("label", "Unknown"),
        method=result.get("method", "unknown"),
        confidence=result.get("confidence") or "low",
        reasoning=result.get("reasoning", ""),
    )


@app.post("/classify/batch", response_model=List[ClassifyResponse])
def classify_batch(request: BatchRequest):
    """
    Classify multiple log messages at once.

    Example body:
        {"logs": ["login failure...", "CPU at 95%...", "..."]}
    """
    if not request.logs:
        raise HTTPException(status_code=400, detail="Logs list cannot be empty")

    if len(request.logs) > 50:
        raise HTTPException(status_code=400, detail="Max 50 logs per batch request")

    results = []
    for log in request.logs:
        result = classify_log(log)
        results.append(ClassifyResponse(
            log=log,
            label=result.get("label", "Unknown"),
            method=result.get("method", "unknown"),
            confidence=result.get("confidence") or "low",
            reasoning=result.get("reasoning", ""),
        ))

    return results


# --- Run directly ---
if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting Log Classifier API...")
    print("📖 API docs available at: http://localhost:8000/docs\n")
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
