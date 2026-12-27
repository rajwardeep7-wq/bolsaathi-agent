# BolSaathi Agent — Voice-to-Action OS for Small Kirana Merchants

**Live Demo:** https://bolsaathi-agent.onrender.com/

## The Overlooked Problem
Millions of small Indian Kirana store owners manage inventory, customer credit (*udhaar*), and payment reminders mentally or in paper notebooks while serving customers. Existing POS apps require manual typing, and standard AI chatbots only generate text—they cannot take real operational actions.

## Our Solution
**BolSaathi Agent** is an autonomous, multilingual (Hindi / Hinglish / English) AI agent powered by **Gemini tool-calling**. A merchant speaks or types a messy command like:
> *"Rahul ne 2kg chini aur 1L tel udhaar liya — ₹320. Kal reminder bhej dena."*

The agent autonomously plans and executes **4 integrated tools** in sequence:
1. `update_inventory` — Deducts/restocks items and triggers real-time `LOW STOCK` alerts.
2. `log_udhaar_ledger` — Records customer credit (`udhaar`) or payment received (`jama`).
3. `draft_payment_reminder` — Generates a polite Hinglish/English WhatsApp reminder.
4. `check_business_summary` — Answers ad-hoc queries on total pending credit and low-stock items.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **AI Agent:** Google Gemini (`gemini-3.5-flash-lite`) via `google-genai` SDK with autonomous multi-step function calling
- **Frontend:** HTML, Tailwind CSS, Vanilla JS + Web Speech API (`hi-IN`)
- **Deployment:** Render

## Local Setup
```bash
pip install -r requirements.txt
# Create .env with GEMINI_API_KEY=your_key
uvicorn app:app --reload
```
