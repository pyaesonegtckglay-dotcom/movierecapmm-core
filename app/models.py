"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ScriptRequest(BaseModel):
    movie_title: str = Field(..., min_length=1, max_length=200, description="Movie title")
    movie_summary: Optional[str] = Field(None, max_length=2000, description="Optional movie summary")
    model: Optional[str] = Field(None, description="LLM model to use (default: gpt-4o-mini)")


class ScriptSection(BaseModel):
    duration: str
    text: str
    style_note: Optional[str] = ""


class ScriptSections(BaseModel):
    hook: ScriptSection
    setup: ScriptSection
    conflict: ScriptSection
    twist: ScriptSection
    cliffhanger: ScriptSection


class ScriptResponse(BaseModel):
    movie_title: str
    input_title: Optional[str] = None
    total_duration: str
    sections: Dict[str, Any]
    hashtags: Optional[List[str]] = []
    viral_score: Optional[str] = None
    movie_summary_provided: Optional[bool] = False
    is_demo: Optional[bool] = False


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    version: str
    service: str
