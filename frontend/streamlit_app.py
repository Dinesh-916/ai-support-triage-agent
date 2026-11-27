import streamlit as st
import sys
import os

# Add root directory to path so we can import app modules directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Load Gemini API key from Streamlit Cloud Secrets if available
if "GOOGLE_API_KEY" in st.secrets:
    os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]

from app.database import init_db, save_ticket, get_recent_tickets, COMPANY_POLICIES
from app.triage_graph import SupportTriageAgent

st.set_page_config(page_title="AI Support Triage Agent", layout="wide")
st.title("🎧 AI Customer Support Triage & Policy Escalation Agent")
st.caption("Powered by LangGraph Conditional Routing, Pydantic Guardrails & Gemini")

@st.cache_resource
def load_agent():
    init_db()
    return SupportTriageAgent()

agent = load_agent()

with st.sidebar:
    st.header("📜 Active Company Policies")
    st.text(COMPANY_POLICIES)

    st.divider()
    st.header("💡 Sample Test Tickets")
    st.markdown("""
    - **Standard Refund ($120):** *"Hi, I bought a plan 5 days ago and used 2,000 tokens. Can I get a $120 refund?"*
    - **High-Value Escalation ($1,200):** *"We were double-charged $1,200 on our enterprise invoice today and need a refund urgently."*
    - **Security Incident:** *"We suspect one of our production API keys was leaked on GitHub!"*
    """)

col1, col2 = st.columns([1, 2])
with col1:
    customer_email = st.text_input("Customer Email", value="alex@enterprise.io")
with col2:
    message = st.text_area(
        "Incoming Support Ticket Message",
        value="We were charged $1,200 twice on our invoice today and need an urgent refund.",
        height=100
    )

if st.button("Triage & Route Ticket", type="primary") and message:
    with st.spinner("Classifying urgency, checking policy rules, and routing ticket..."):
        res = agent.run(customer_email, message)
        save_ticket(
            customer_email,
            message,
            res["category"],
            res["urgency"],
            res["requires_escalation"],
            res["draft_reply"]
        )

        m1, m2, m3 = st.columns(3)
        m1.metric("Category", res["category"])
        m2.metric("Urgency Level", res["urgency"])
        m3.metric(
            "Routing Decision",
            "🚨 Human Escalation" if res["requires_escalation"] else "✅ Auto-Resolved"
        )

        if res["requires_escalation"]:
            st.warning(f"**Escalation Triggered:** {res['escalation_reason']}")
        else:
            st.success(f"**Policy Check Passed:** {res['escalation_reason']}")

        st.subheader("✉️ Generated Response / Escalation Handoff")
        st.text_area("Draft Output", value=res["draft_reply"], height=220)

st.divider()
st.subheader("🗂️ Ticket Triage Queue (Database Log)")
tickets = get_recent_tickets(limit=6)
if tickets:
    for t in tickets:
        badge = "🚨 ESCALATED" if t["requires_escalation"] else "✅ AUTO-RESOLVED"
        with st.expander(f"[{badge}] {t['category']} ({t['urgency']}) — {t['customer_email']}"):
            st.markdown(f"**Customer Message:** {t['message']}")
            st.markdown("**Agent Draft:**")
            st.code(t["draft_reply"])
else:
    st.info("No tickets processed yet. Submit a ticket above to test the routing agent!")
