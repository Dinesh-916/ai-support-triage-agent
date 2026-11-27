import sqlite3
from datetime import datetime

DB_PATH = "support_tickets.db"

COMPANY_POLICIES = """
[POLICY-01: Refunds & Billing]
- Full refunds are eligible within 14 days of purchase if API usage is under 10,000 tokens.
- Refunds above $500 require mandatory Senior Billing Specialist approval (Human Escalation).
- Duplicate charges are refunded immediately within 24 hours.

[POLICY-02: Technical Outages & SLA]
- Enterprise tier customers have a 99.9% uptime SLA with a 1-hour response time for P1 outages.
- API rate-limit (429) errors can be resolved by enabling exponential backoff or upgrading tier.
- Production database corruption or data-loss reports must be escalated immediately to On-Call Engineering.

[POLICY-03: Account Security & Compliance]
- Suspected unauthorized access, leaked API keys, or GDPR data deletion requests require immediate escalation to the Security & Compliance team.
"""

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_email TEXT,
            message TEXT,
            category TEXT,
            urgency TEXT,
            requires_escalation INTEGER,
            draft_reply TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_ticket(email: str, message: str, category: str, urgency: str, escalate: bool, reply: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO tickets (customer_email, message, category, urgency, requires_escalation, draft_reply, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (email, message, category, urgency, int(escalate), reply, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()

def get_recent_tickets(limit: int = 8):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """SELECT customer_email, message, category, urgency, requires_escalation, draft_reply, created_at
           FROM tickets ORDER BY id DESC LIMIT ?""",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "customer_email": r[0],
            "message": r[1],
            "category": r[2],
            "urgency": r[3],
            "requires_escalation": bool(r[4]),
            "draft_reply": r[5],
            "created_at": r[6]
        }
        for r in rows
    ]
