from typing import TypedDict, List, Optional, Dict, Any
from pydantic import BaseModel

class ClassificationResult(BaseModel):
    priority: str
    category: str

class EnrichmentResult(BaseModel):
    suggested_response: str
    sentiment: str

class WorkRequest(BaseModel):
    request_id: str
    type: str
    payload: str

class WorkflowResult(BaseModel):
    request_id: str
    original_request: WorkRequest
    classification: Optional[ClassificationResult] = None
    enrichment: Optional[EnrichmentResult] = None
    audit_trail: List[str] = []
    status: str = "PENDING"

class AgentState(TypedDict):
    request: WorkRequest
    result: WorkflowResult
    current_step: str
