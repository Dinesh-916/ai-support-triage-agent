# ai-support-triage-agent
# 🎧 AI Customer Support Triage & Policy Escalation Agent

🔗 **Live Demo:** https://ai-support-triage-agent-aehb9uargtfqkfdavkyexs.streamlit.app/ 
📖 **Visual Walkthrough:** [View DEMO.md](DEMO.md)

## Overview
A production-grade **AI Customer Support Triage & Routing Agent** built with **LangGraph**, **Google Gemini**, **Pydantic**, and **FastAPI**. The system classifies incoming customer tickets, checks company billing/SLA/security policies, enforces Human-in-the-Loop escalation guardrails for high-risk or high-value issues, logs every ticket to a relational database, and drafts policy-grounded responses.

## Architecture
```mermaid
graph LR
    A[Incoming Ticket] --> B[Classify & Policy Check Node]
    B --> C{Requires Human Escalation?}
    C -->|Yes: >$500 / P1 / Security| D[Escalate to Senior Specialist]
    C -->|No: Standard Policy| E[Auto-Draft Grounded Reply]
    D --> F[(SQLite Ticket Queue)]
    E --> F
    F --> G[Streamlit Dashboard]
```

## Key Features
* **Structured Ticket Classification:** Uses Pydantic models to categorize tickets and score urgency (`Low`, `Medium`, `High`, `Critical`).
* **Human-in-the-Loop Escalation Guardrails:** Automatically routes high-value refunds (`>$500`), production outages, and security breaches to human specialists.
* **Policy-Grounded Responses:** Cites exact internal policy IDs (`POLICY-01`, `POLICY-02`, `POLICY-03`) to prevent unauthorized promises.
* **Persistent Ticket Queue:** Logs all triaged tickets to a SQLite database with live queue inspection in the UI.
* **Full-Stack & Containerized:** FastAPI REST backend, Streamlit UI, and Docker Compose orchestration.

## Quick Start (Docker)
1. Clone the repository and create your environment file:
   ```bash
   cp .env.example .env
   ```
2. Add your `GOOGLE_API_KEY` inside `.env`.
3. Run with Docker Compose:
   ```bash
   docker-compose up --build
   ```
4. Open `http://localhost:8501` for the UI and `http://localhost:8000/docs` for Swagger API docs.
