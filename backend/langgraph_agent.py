from typing import TypedDict, Optional, Dict, Any
from langgraph.graph import StateGraph, END
from groq_client import call_groq


# ---- Shared state passed between nodes ----
class AgentState(TypedDict):
    user_message: str                  # the prompt, edit instruction, or extracted doc text
    existing_complaint: Dict[str, Any]  # current form data (empty dict if new complaint)
    updated_complaint: Dict[str, Any]   # after extraction/merge
    risk_assessment: Dict[str, Any]     # AI copilot panel output
    reply: str                          # conversational reply for the chat bubble


COMPLAINT_FIELDS = [
    "complaint_source", "product_name", "product_strength", "batch_number",
    "manufacturing_date", "expiry_date", "customer_name", "complaint_description",
    "affected_quantity", "unit", "date_received", "complaint_type",
    "dosage_form", "country", "priority",
]
CRITICAL_FIELDS = ["product_name", "batch_number", "manufacturing_date", "expiry_date", "customer_name", "complaint_description"]

# ---- Node 1: Extract / merge complaint fields ----
def extract_node(state: AgentState) -> AgentState:
    system_prompt = f"""You are a pharmaceutical QMS complaint intake assistant.
Extract structured complaint data from the user's message.

Fields to extract (use null if not mentioned): {COMPLAINT_FIELDS}

Field definitions (do not confuse these):
- complaint_source: HOW the complaint was received - one of "Phone", "Email", "Portal", "In-person", "Letter". Infer from context (e.g. "called" = Phone). Do NOT put a company/person name here.
- customer_name: WHO filed the complaint - the pharmacy, distributor, or person's name (e.g. "Apollo Pharmacy").
- complaint_description: a plain-language summary of what went wrong (e.g. "discolored capsules"). Always populate this if any defect/issue is described, even briefly.

You are given the EXISTING complaint data (may be empty for a new complaint).
Rules:
- If the user is providing NEW information, merge it into the existing data.
- NEVER overwrite an existing field with null - only overwrite a field if the user explicitly gives a new value for it.
- complaint_type should be one of: "Quality", "Packaging", "Labeling", "Efficacy", "Other".
- priority should be one of: "Low", "Medium", "High" (urgency of handling, separate from severity).
- Return ONLY a JSON object with exactly these keys: {COMPLAINT_FIELDS}
"""
    user_prompt = f"""EXISTING COMPLAINT DATA:
{state['existing_complaint']}

USER MESSAGE:
{state['user_message']}
"""
    extracted = call_groq(system_prompt, user_prompt, json_mode=True)

    merged = dict(state["existing_complaint"])
    for field in COMPLAINT_FIELDS:
        new_value = extracted.get(field)
        if new_value not in (None, "", "null"):
            merged[field] = new_value

    state["updated_complaint"] = merged
    return state


# ---- Node 2: Risk assessment reasoning ----
def risk_node(state: AgentState) -> AgentState:
    # Call 1: core risk assessment
    risk_system_prompt = """You are a QA risk assessment expert for pharmaceutical manufacturing complaints.
Given complaint details, classify severity and recommend next action.

Return ONLY a JSON object with these keys:
- severity: one of "Minor", "Major", "Critical"
- next_action: a short actionable recommendation
- root_cause_hint: a brief plausible root cause hypothesis
- reasoning: 1-2 sentences explaining the severity classification
"""
    user_prompt = f"COMPLAINT DATA:\n{state['updated_complaint']}"
    risk = call_groq(risk_system_prompt, user_prompt, json_mode=True, model="openai/gpt-oss-120b")

    # Call 2: documentation quality - completeness, CAPA, summary
    docs_system_prompt = f"""You are a QA documentation assistant for pharmaceutical complaints.

Return ONLY a JSON object with these keys:
- capa_recommendation: one sentence combining an immediate correction and a longer-term preventive action
- completeness_status: "Complete" if all of these fields are present and non-null: {CRITICAL_FIELDS} - otherwise a comma-separated list of which ones are missing
- summary: one-sentence executive summary of the complaint for a QA report
"""
    docs = call_groq(docs_system_prompt, user_prompt, json_mode=True, model="openai/gpt-oss-120b")
    print("DEBUG docs response:", docs)
    state["risk_assessment"] = {**risk, **docs}
    return state

# ---- Node 3: Conversational reply for the chat bubble ----
def reply_node(state: AgentState) -> AgentState:
    system_prompt = """You are a friendly QMS copilot assistant. In 1-2 short sentences,
confirm what was just logged or updated in the complaint form. Be concise and professional.
Do not return JSON - return plain text only."""
    user_prompt = f"Updated complaint: {state['updated_complaint']}\nRisk assessment: {state['risk_assessment']}"

    reply = call_groq(system_prompt, user_prompt, json_mode=False)
    state["reply"] = reply
    return state


# ---- Build the graph ----
def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("extract_complaint", extract_node)
    graph.add_node("assess_risk", risk_node)
    graph.add_node("generate_reply", reply_node)

    graph.set_entry_point("extract_complaint")

    graph.add_edge("extract_complaint", "assess_risk")
    graph.add_edge("assess_risk", "generate_reply")
    graph.add_edge("generate_reply", END)

    return graph.compile()


agent = build_agent()


def run_agent(user_message: str, existing_complaint: Optional[dict] = None) -> dict:
    """Entry point called by the FastAPI routes."""
    initial_state: AgentState = {
        "user_message": user_message,
        "existing_complaint": existing_complaint or {},
        "updated_complaint": {},
        "risk_assessment": {},
        "reply": "",
    }
    result = agent.invoke(initial_state)
    return {
        "reply": result["reply"],
        "complaint": result["updated_complaint"],
        "risk_assessment": result["risk_assessment"],
    }