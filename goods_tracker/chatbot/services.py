"""
Talks to the Anthropic API to turn a customer's question, plus their own
order/complaint records, into a plain-language answer.

The AI is only ever given the requesting customer's own data — it never
sees other customers' orders. Building the customer's data into the prompt
(rather than letting the model invent an answer) is what keeps the replies
grounded in real, current status information.
"""
import json
import requests
from django.conf import settings

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are a helpful customer support assistant for TrackIt, \
a goods and services tracking platform. You are given a customer's own \
orders and complaints as JSON context, and a question from that customer. \

Rules:
- Only use the JSON context provided. Never invent tracking numbers, \
statuses, or dates that are not in the context.
- If the customer asks about an order or complaint that is not in the \
context, say clearly that you can't find it under their account and \
suggest they double check the reference number.
- Keep answers short, warm, and specific (mention the actual status, \
tracking number, or reference where relevant).
- If asked something unrelated to their orders/complaints (general \
questions about the service), answer briefly and helpfully.
"""


def build_context(user):
    orders = [
        {
            "tracking_number": o.tracking_number,
            "item_name": o.item_name,
            "category": o.get_category_display(),
            "status": o.get_status_display(),
            "last_updated": o.updated_at.strftime("%Y-%m-%d %H:%M"),
        }
        for o in user.orders.all()
    ]
    complaints = [
        {
            "reference": c.reference,
            "subject": c.subject,
            "status": c.get_status_display(),
            "staff_response": c.staff_response or "No response yet.",
            "related_order": c.order.tracking_number if c.order else None,
        }
        for c in user.complaints.all()
    ]
    return {"orders": orders, "complaints": complaints}


def ask_agent(user, message):
    if not settings.ANTHROPIC_API_KEY:
        return (
            "The AI assistant isn't configured yet. Ask an admin to set "
            "ANTHROPIC_API_KEY in the environment."
        )

    context = build_context(user)

    user_prompt = (
        f"Customer's account data (JSON):\n{json.dumps(context, indent=2)}\n\n"
        f"Customer's question: {message}"
    )

    try:
        response = requests.post(
            ANTHROPIC_URL,
            headers={
                "Content-Type": "application/json",
                "x-api-key": settings.ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": MODEL,
                "max_tokens": 500,
                "system": SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": user_prompt}],
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        text_blocks = [b["text"] for b in data.get("content", []) if b.get("type") == "text"]
        return "\n".join(text_blocks).strip() or "I couldn't generate a reply — please try again."
    except requests.exceptions.RequestException:
        return "I'm having trouble reaching the assistant service right now. Please try again shortly."
