from fastapi import FastAPI
from pydantic import BaseModel
from app.database import init_db, save_ticket, get_recent_tickets
from app.triage_graph import SupportTriageAgent

app = FastAPI(title="AI Customer Support Triage & Routing Agent")
init_db()
agent = SupportTriageAgent()

class TicketRequest(BaseModel):
    customer_email: str
    message: str

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/triage")
def triage_ticket(req: TicketRequest):
    result = agent.run(req.customer_email, req.message)
    save_ticket(
        req.customer_email,
        req.message,
        result["category"],
        result["urgency"],
        result["requires_escalation"],
        result["draft_reply"]
    )
    return {
        "customer_email": req.customer_email,
        "category": result["category"],
        "urgency": result["urgency"],
        "requires_escalation": result["requires_escalation"],
        "escalation_reason": result["escalation_reason"],
        "draft_reply": result["draft_reply"]
    }

@app.get("/tickets")
def list_tickets():
    return {"tickets": get_recent_tickets()}
