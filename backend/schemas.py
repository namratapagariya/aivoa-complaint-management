from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class RiskAssessmentSchema(BaseModel):
    severity: Optional[str] = None
    next_action: Optional[str] = None
    root_cause_hint: Optional[str] = None
    reasoning: Optional[str] = None
    capa_recommendation: Optional[str] = None
    completeness_status: Optional[str] = None
    summary: Optional[str] = None
    class Config:
        from_attributes = True


class ComplaintBase(BaseModel):
    complaint_source: Optional[str] = None
    product_name: Optional[str] = None
    product_strength: Optional[str] = None
    batch_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    customer_name: Optional[str] = None
    complaint_description: Optional[str] = None
    affected_quantity: Optional[str] = None
    unit: Optional[str] = None
    date_received: Optional[str] = None
    complaint_type: Optional[str] = None
    dosage_form: Optional[str] = None
    country: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


class ComplaintResponse(ComplaintBase):
    id: int
    chat_history: Optional[List[Dict[str, Any]]] = []
    risk_assessment: Optional[RiskAssessmentSchema] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_duplicate: Optional[bool] = False
    duplicate_of_id: Optional[int] = None

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str
    complaint_id: Optional[int] = None  # None = new complaint, otherwise = editing existing one


class ChatResponse(BaseModel):
    reply: str                          # AI's conversational response, shown in copilot chat
    complaint: ComplaintResponse        # updated form state to push to frontend