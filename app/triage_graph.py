from typing import TypedDict, Literal
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field
from app.database import COMPANY_POLICIES

load_dotenv()

class TicketState(TypedDict):
    customer_email: str
    message: str
    category: str
    urgency: str
    requires_escalation: bool
    escalation_reason: str
    policy_reference: str
    draft_reply: str

class TriageClassification(BaseModel):
    category: Literal["Billing & Refunds", "Technical Support", "Security & Compliance", "General Inquiry"]
    urgency: Literal["Low", "Medium", "High", "Critical"]
    requires_escalation: bool = Field(description="True if ticket involves refunds >$500, production outages, data loss, or security breaches")
    escalation_reason: str = Field(description="Short explanation of why human escalation is or is not required")

def _extract_text(content) -> str:
    if isinstance(content, list):
        return "".join([block.get("text", "") for block in content if isinstance(block, dict)])
    return str(content)

class SupportTriageAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)
        self.graph = self._build_graph()

    def classify_node(self, state: TicketState):
        classifier = self.llm.with_structured_output(TriageClassification)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an enterprise support triage engine. Classify the ticket and evaluate escalation rules against company policy:\n{policies}"),
            ("human", "Customer Email: {email}\nMessage:\n{message}")
        ])
        result = (prompt | classifier).invoke({
            "policies": COMPANY_POLICIES,
            "email": state["customer_email"],
            "message": state["message"]
        })
        return {
            "category": result.category,
            "urgency": result.urgency,
            "requires_escalation": result.requires_escalation,
            "escalation_reason": result.escalation_reason
        }

    def auto_resolve_node(self, state: TicketState):
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Write a polite, concise customer support reply grounded strictly in the Company Policies below. Cite the exact Policy ID (e.g., POLICY-01).\n\nPolicies:\n{policies}"),
            ("human", "Customer: {email}\nCategory: {category}\nMessage: {message}")
        ])
        response = (prompt | self.llm).invoke({
            "policies": COMPANY_POLICIES,
            "email": state["customer_email"],
            "category": state["category"],
            "message": state["message"]
        })
        return {"draft_reply": _extract_text(response.content)}

    def escalate_node(self, state: TicketState):
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Write an empathetic acknowledgment message telling the customer their high-priority ticket has been escalated to a Senior Specialist, plus an internal summary note for the human agent. Ground in Company Policies:\n{policies}"),
            ("human", "Customer: {email}\nCategory: {category}\nUrgency: {urgency}\nEscalation Reason: {reason}\nMessage: {message}")
        ])
        response = (prompt | self.llm).invoke({
            "policies": COMPANY_POLICIES,
            "email": state["customer_email"],
            "category": state["category"],
            "urgency": state["urgency"],
            "reason": state["escalation_reason"],
            "message": state["message"]
        })
        return {"draft_reply": _extract_text(response.content)}

    def route_ticket(self, state: TicketState):
        if state["requires_escalation"] or state["urgency"] == "Critical":
            return "escalate"
        return "auto_resolve"

    def _build_graph(self):
        workflow = StateGraph(TicketState)
        workflow.add_node("classify", self.classify_node)
        workflow.add_node("auto_resolve", self.auto_resolve_node)
        workflow.add_node("escalate", self.escalate_node)

        workflow.set_entry_point("classify")
        workflow.add_conditional_edges(
            "classify",
            self.route_ticket,
            {"escalate": "escalate", "auto_resolve": "auto_resolve"}
        )
        workflow.add_edge("auto_resolve", END)
        workflow.add_edge("escalate", END)
        return workflow.compile()

    def run(self, customer_email: str, message: str):
        initial_state = {
            "customer_email": customer_email,
            "message": message,
            "category": "",
            "urgency": "",
            "requires_escalation": False,
            "escalation_reason": "",
            "policy_reference": "",
            "draft_reply": ""
        }
        return self.graph.invoke(initial_state)
