m# 🚀 Live Deployment & Visual Walkthrough (`DEMO.md`)

🔗 **Try the Live App:** https://ai-support-triage-agent-aehb9uargtfqkfdavkyexs.streamlit.app/

This visual guide walks through deploying the **AI Customer Support Triage & Policy Escalation Agent** to Streamlit Community Cloud and testing automated policy routing.

---

## Step 1: Streamlit Community Cloud Portfolio Workspace
All four production AI applications (`enterprise-rag-guardrails`, `autonomous-research-agent`, `nl-to-sql-analyst`, and `ai-support-triage-agent`) deployed and running on Streamlit Cloud.

<img width="958" height="441" alt="Screenshot 2026-11-28 005737" src="https://github.com/user-attachments/assets/10d37b24-3793-4ad2-8b06-ba00f0a64569" />
<img width="955" height="479" alt="Screenshot 2026-11-27 224239" src="https://github.com/user-attachments/assets/d7df7047-a9c2-4c64-9e0d-62c70ca930aa" />


---

## Step 2: Select Public GitHub Repository Deployment
Click **Create app** and choose **Deploy a public app from GitHub** to connect `Dinesh-916/ai-support-triage-agent` (`frontend/streamlit_app.py`).

<img width="959" height="473" alt="Screenshot 2026-11-27 224303" src="https://github.com/user-attachments/assets/eb5fb56d-8828-42e0-8fb4-36ba07a71a07" />

---

## Step 3: Live Triage Dashboard & Policy Knowledge Base
Once deployed, the left sidebar displays active company rules (`POLICY-01`, `POLICY-02`, `POLICY-03`) alongside sample test tickets, while the main panel initializes the ticket queue.

<img width="959" height="509" alt="Screenshot 2026-11-27 225812" src="https://github.com/user-attachments/assets/c87b7bde-37aa-48ac-a88d-49506d43c7a4" />

<img width="1908" height="2019" alt="screencapture-ai-support-triage-agent-aehb9uargtfqkfdavkyexs-streamlit-app-2026-11-28-00_53_52" src="https://github.com/user-attachments/assets/514facf3-abce-488a-829c-f21a055b1fb5" />

---

## Step 4: Automated Policy Grounding & Human-in-the-Loop Escalation
1. Submit a high-value billing ticket (*"We were charged $1,200 twice on our invoice today and need an urgent refund."*).
2. The LangGraph agent classifies the ticket as **Billing & Refunds** (`High` urgency) and automatically triggers **Human Escalation** because the refund exceeds the $500 threshold in `POLICY-01`.

<img width="1908" height="2019" alt="screencapture-ai-support-triage-agent-aehb9uargtfqkfdavkyexs-streamlit-app-2026-11-28-00_54_45" src="https://github.com/user-attachments/assets/77ec1f8d-dd3d-49e3-9163-891d18cc0e9d" />

