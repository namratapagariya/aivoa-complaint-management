from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Complaint, RiskAssessment
from schemas import ChatRequest, ChatResponse, ComplaintResponse
from langgraph_agent import run_agent
from document_parser import extract_text_from_upload

router = APIRouter()


def _complaint_to_dict(complaint: Complaint) -> dict:
    """Pulls just the form fields out of a Complaint row, for feeding back into the agent."""
    return {
        "complaint_source": complaint.complaint_source,
        "product_name": complaint.product_name,
        "product_strength": complaint.product_strength,
        "batch_number": complaint.batch_number,
        "manufacturing_date": complaint.manufacturing_date,
        "expiry_date": complaint.expiry_date,
        "customer_name": complaint.customer_name,
        "complaint_description": complaint.complaint_description,
        "affected_quantity": complaint.affected_quantity,
        "unit": complaint.unit,
        "date_received": complaint.date_received,
        "complaint_type": complaint.complaint_type,
        "dosage_form": complaint.dosage_form,
        "country": complaint.country,
        "priority": complaint.priority,
    } if complaint else {}


def _save_agent_result(db: Session, complaint_id: int | None, result: dict, user_message: str) -> Complaint:
    """Creates or updates a Complaint + its RiskAssessment from the agent's output."""
    if complaint_id:
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not complaint:
            raise HTTPException(status_code=404, detail="Complaint not found")
    else:
        complaint = Complaint()
        db.add(complaint)

    for field, value in result["complaint"].items():
        setattr(complaint, field, value)
    if complaint.status == "Submitted":
        complaint.status = "Draft"  

    history = list(complaint.chat_history or [])
    history = history + [
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": result["reply"]},
    ]
    complaint.chat_history = history
    db.flush()  # ensures complaint.id exists before touching risk_assessment

    if complaint.risk_assessment:
        ra = complaint.risk_assessment
    else:
        ra = RiskAssessment(complaint_id=complaint.id)
        db.add(ra)

    risk = result["risk_assessment"]
    ra.severity = risk.get("severity")
    ra.next_action = risk.get("next_action")
    ra.root_cause_hint = risk.get("root_cause_hint")
    ra.reasoning = risk.get("reasoning")
    ra.capa_recommendation = risk.get("capa_recommendation")
    ra.completeness_status = risk.get("completeness_status")
    ra.summary = risk.get("summary")

    db.commit()
    db.refresh(complaint)

    # Duplicate detection: same product + batch number on a different complaint
    duplicate = None
    if complaint.product_name and complaint.batch_number:
        duplicate = (
            db.query(Complaint)
            .filter(
                Complaint.id != complaint.id,
                Complaint.product_name.ilike(complaint.product_name),
                Complaint.batch_number.ilike(complaint.batch_number),
            )
            .first()
        )
    complaint.is_duplicate = duplicate is not None
    complaint.duplicate_of_id = duplicate.id if duplicate else None
    db.commit()
    db.refresh(complaint)

    return complaint


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Handles both the log tool (complaint_id=None) and edit tool (complaint_id set)."""
    existing = {}
    if request.complaint_id:
        existing_complaint = db.query(Complaint).filter(Complaint.id == request.complaint_id).first()
        if not existing_complaint:
            raise HTTPException(status_code=404, detail="Complaint not found")
        existing = _complaint_to_dict(existing_complaint)

    result = run_agent(request.message, existing)
    complaint = _save_agent_result(db, request.complaint_id, result, request.message)

    return ChatResponse(reply=result["reply"], complaint=complaint)


@router.post("/upload-document", response_model=ChatResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Document extraction tool - PDF or text file becomes a new complaint."""
    file_bytes = await file.read()
    try:
        extracted_text = extract_text_from_upload(file.filename, file_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    result = run_agent(extracted_text, {})
    complaint = _save_agent_result(db, None, result, f"[Uploaded document: {file.filename}]")

    return ChatResponse(reply=result["reply"], complaint=complaint)


@router.get("/complaints/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint
@router.patch("/complaints/{complaint_id}/confirm", response_model=ComplaintResponse)
def confirm_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    complaint.status = "Submitted"
    db.commit()
    db.refresh(complaint)
    return complaint