import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import TOOL_FUNCTIONS, TOOL_MAP

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_ID = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """
You are BolSaathi, an autonomous AI Voice-to-Action Agent for Indian Kirana stores.
You understand messy Hindi, Hinglish, Bengali, and English merchant commands.
Rules:
1. Always call ALL relevant tools to complete the user's request (e.g., if a customer takes items on credit and asks for a reminder, call update_inventory for each item, log_udhaar_ledger, AND draft_payment_reminder).
2. For inventory sold/given out, pass a NEGATIVE qty_change. For restocking, pass a POSITIVE qty_change.
3. For credit given, pass tx_type='udhaar'. For money received/paid back, pass tx_type='jama'.
4. After executing tools, reply in 2-3 concise, friendly lines summarizing every action taken.
"""


def run_agent(user_command: str) -> dict:
    trace = []
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=user_command)])]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=TOOL_FUNCTIONS,
        temperature=0.1,
    )

    # Multi-step autonomous loop (handles chained tool calls)
    for step in range(5):
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=contents,
            config=config,
        )

        candidate = response.candidates[0]
        contents.append(candidate.content)

        if not response.function_calls:
            return {
                "reply": response.text or "Done! Store records updated.",
                "trace": trace,
            }

        tool_response_parts = []
        for fc in response.function_calls:
            fn_name = fc.name
            fn_args = dict(fc.args) if fc.args else {}
            fn = TOOL_MAP.get(fn_name)
            result = fn(**fn_args) if fn else {"error": f"Unknown tool: {fn_name}"}

            trace.append({
                "step": len(trace) + 1,
                "tool": fn_name,
                "args": fn_args,
                "result": result,
            })

            tool_response_parts.append(
                types.Part.from_function_response(name=fn_name, response={"result": result})
            )

        contents.append(types.Content(role="user", parts=tool_response_parts))

    return {
        "reply": "Actions completed.",
        "trace": trace,
    }