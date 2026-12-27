from datetime import datetime
from typing import Dict, Any, List

# Pre-seeded Kirana store state (looks alive immediately for judges)
STATE: Dict[str, Any] = {
    "inventory": {
        "chini": {"name": "Chini (Sugar)", "qty": 4.0, "unit": "kg", "threshold": 3.0},
        "aata": {"name": "Aata (Flour)", "qty": 20.0, "unit": "kg", "threshold": 5.0},
        "tel": {"name": "Mustard Oil (Tel)", "qty": 2.0, "unit": "L", "threshold": 2.0},
        "maggi": {"name": "Maggi Noodles", "qty": 30.0, "unit": "packs", "threshold": 10.0},
        "dal": {"name": "Toor Dal", "qty": 3.5, "unit": "kg", "threshold": 3.0},
        "chai": {"name": "Chai Patti", "qty": 1.0, "unit": "kg", "threshold": 1.0},
    },
    "udhaar": {
        "rahul": {"name": "Rahul", "balance": 150.0, "last_note": "Previous milk & bread"},
        "suresh": {"name": "Suresh", "balance": 500.0, "last_note": "Monthly ration"},
        "anita": {"name": "Anita", "balance": 0.0, "last_note": "All clear"},
    },
    "reminders": [],
    "actions_count": 0,
}

# Common Hinglish/English aliases so tool calls match reliably
ITEM_ALIASES = {
    "sugar": "chini", "chini": "chini", "cheeni": "chini",
    "flour": "aata", "aata": "aata", "atta": "aata",
    "oil": "tel", "tel": "tel", "mustard oil": "tel", "sarson tel": "tel",
    "maggi": "maggi", "noodles": "maggi",
    "dal": "dal", "toor dal": "dal",
    "tea": "chai", "chai": "chai", "chai patti": "chai",
}


def update_inventory(item: str, qty_change: float, unit: str = "kg") -> dict:
    """Update Kirana store inventory stock. Use negative qty_change for sales/items given out, positive for restocking."""
    key = ITEM_ALIASES.get(item.strip().lower(), item.strip().lower())
    if key not in STATE["inventory"]:
        STATE["inventory"][key] = {
            "name": item.strip().title(),
            "qty": max(0.0, qty_change),
            "unit": unit,
            "threshold": 2.0,
        }
    else:
        STATE["inventory"][key]["qty"] = round(max(0.0, STATE["inventory"][key]["qty"] + qty_change), 2)

    record = STATE["inventory"][key]
    low_stock = record["qty"] <= record["threshold"]
    STATE["actions_count"] += 1
    return {
        "status": "updated",
        "item": record["name"],
        "new_qty": record["qty"],
        "unit": record["unit"],
        "low_stock_alert": low_stock,
    }


def log_udhaar_ledger(customer_name: str, amount: float, tx_type: str, note: str = "") -> dict:
    """Record a customer credit (tx_type='udhaar') or payment received (tx_type='jama')."""
    key = customer_name.strip().lower()
    if key not in STATE["udhaar"]:
        STATE["udhaar"][key] = {"name": customer_name.strip().title(), "balance": 0.0, "last_note": ""}

    if tx_type.lower() == "udhaar":
        STATE["udhaar"][key]["balance"] = round(STATE["udhaar"][key]["balance"] + abs(amount), 2)
    else:
        STATE["udhaar"][key]["balance"] = round(max(0.0, STATE["udhaar"][key]["balance"] - abs(amount)), 2)

    STATE["udhaar"][key]["last_note"] = note or f"{tx_type.upper()} ₹{abs(amount)}"
    STATE["actions_count"] += 1
    return {
        "status": "logged",
        "customer": STATE["udhaar"][key]["name"],
        "tx_type": tx_type,
        "amount": abs(amount),
        "new_balance": STATE["udhaar"][key]["balance"],
    }


def draft_payment_reminder(customer_name: str, amount: float, language: str = "hinglish") -> dict:
    """Draft a polite WhatsApp/SMS payment reminder for a customer."""
    if language.lower() == "english":
        msg = f"Namaste {customer_name} ji, a gentle reminder that your balance of ₹{amount:.0f} is pending at our store. Please settle it at your convenience. Thank you!"
    else:
        msg = f"Namaste {customer_name} ji 🙏 Aapka ₹{amount:.0f} ka udhaar pending hai. Suvidha anusaar jama kar dijiyega. Dhanyavaad!"

    reminder = {
        "customer": customer_name.strip().title(),
        "amount": amount,
        "message": msg,
        "time": datetime.now().strftime("%I:%M %p"),
    }
    STATE["reminders"].insert(0, reminder)
    STATE["actions_count"] += 1
    return {"status": "drafted", "reminder": reminder}


def check_business_summary(query: str = "all") -> dict:
    """Return a summary of pending udhaar and low-stock items."""
    total_udhaar = sum(c["balance"] for c in STATE["udhaar"].values())
    low_stock_items = [
        f"{v['name']} ({v['qty']} {v['unit']})"
        for v in STATE["inventory"].values()
        if v["qty"] <= v["threshold"]
    ]
    top_debtors = sorted(
        [{"name": c["name"], "balance": c["balance"]} for c in STATE["udhaar"].values() if c["balance"] > 0],
        key=lambda x: x["balance"],
        reverse=True,
    )
    STATE["actions_count"] += 1
    return {
        "total_udhaar_pending": total_udhaar,
        "low_stock_items": low_stock_items,
        "top_debtors": top_debtors,
    }


TOOL_FUNCTIONS = [
    update_inventory,
    log_udhaar_ledger,
    draft_payment_reminder,
    check_business_summary,
]

TOOL_MAP = {fn.__name__: fn for fn in TOOL_FUNCTIONS}