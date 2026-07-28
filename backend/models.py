from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)

    # Core complaint fields (Log Customer Complaint form - left side)
    product_name = Column(String, nullable=True)
    product_strength = Column(String, nullable=True)
    batch_number = Column(String, nullable=True)
    manufacturing_date = Column(String, nullable=True)
    expiry_date = Column(String, nullable=True)
    customer_name = Column(String, nullable=True)
    complaint_description = Column(Text, nullable=True)
    affected_quantity = Column(String, nullable=True)
    date_received = Column(String, nullable=True)
    complaint_type = Column(String, nullable=True)  # e.g. "Quality", "Packaging", "Labeling"
    complaint_source = Column(String, nullable=True)   # e.g. "Phone", "Email", "Portal"
    dosage_form = Column(String, nullable=True)          # e.g. "Capsule", "Tablet"
    unit = Column(String, nullable=True)                 # e.g. "Capsules", "kg", "HDPE drums"
    country = Column(String, nullable=True)
    priority = Column(String, nullable=True)              # e.g. "Low", "Medium", "High"
    status = Column(String, nullable=True, default="Draft")  # "Draft" or "Submitted"
    is_duplicate = Column(Boolean, default=False)
    duplicate_of_id = Column(Integer, ForeignKey("complaints.id"), nullable=True)

    # Conversation history with the AI copilot (so edits have context)
    chat_history = Column(JSON, default=list)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    risk_assessment = relationship(
        "RiskAssessment", back_populates="complaint", uselist=False, cascade="all, delete-orphan"
    )


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), unique=True)
    severity = Column(String, nullable=True)          # e.g. "Minor", "Major", "Critical"
    next_action = Column(String, nullable=True)        # e.g. "Route to QA investigation"
    root_cause_hint = Column(Text, nullable=True)
    reasoning = Column(Text, nullable=True)             # AI's explanation, shown in copilot UI
    capa_recommendation = Column(Text, nullable=True)   # bonus: suggested CAPA action
    completeness_status = Column(Text, nullable=True)   # bonus: missing-fields checker
    summary = Column(Text, nullable=True)               # bonus: short AI-generated complaint summary
    complaint = relationship("Complaint", back_populates="risk_assessment")