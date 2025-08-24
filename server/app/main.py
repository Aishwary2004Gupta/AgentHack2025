from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal

from app.models import LearningBundle
from app.agents.lesson_agent import generate_with_portia, generate_mock
from app.config import get_settings

app = FastAPI(title="Learning Companion — Portia AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BundleRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=120)
    level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    minutes: int = Field(5, ge=5, le=30)

@app.get("/api/health")
def health():
    st = get_settings()
    return {
        "ok": True,
        "portia_enabled": st.portia_enabled,
        "use_portia": st.use_portia,
    }

@app.post("/api/bundle", response_model=LearningBundle)
def build_bundle(req: BundleRequest):
    # Try Portia, fall back to mock
    bundle = generate_with_portia(req.topic, req.level, req.minutes)
    if bundle:
        return bundle

    if get_settings().use_portia:
        # The user intended to use Portia but keys/setup failed
        raise HTTPException(status_code=500, detail="Portia not available. Check .env keys and try again.")

    # In mock mode, return a deterministic bundle
    return generate_mock(req.topic, req.level, req.minutes)