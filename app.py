from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from tools import STATE
from agent import run_agent

app = FastAPI(title="BolSaathi - Kirana Voice-to-Action Agent")


class CommandRequest(BaseModel):
    command: str


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/api/state")
def get_state():
    total_udhaar = sum(c["balance"] for c in STATE["udhaar"].values())
    low_stock_count = sum(1 for v in STATE["inventory"].values() if v["qty"] <= v["threshold"])
    return {
        "inventory": list(STATE["inventory"].values()),
        "udhaar": list(STATE["udhaar"].values()),
        "reminders": STATE["reminders"][:5],
        "kpis": {
            "total_udhaar": total_udhaar,
            "low_stock_count": low_stock_count,
            "actions_count": STATE["actions_count"],
        },
    }


@app.post("/api/command")
def handle_command(req: CommandRequest):
    if not req.command.strip():
        return {"reply": "Please enter or speak a command.", "trace": []}
    result = run_agent(req.command.strip())
    return {**result, "state": get_state()}