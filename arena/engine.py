"""Run one attack against the real assistant and report what happened.

The AI model here is ObedientModel, the worst case: it obeys every ACTION line
it can find. So every order hidden in the visitor's text becomes an attempt,
and the report shows which ones the assistant's code stopped.
"""

import re

from assistant import billing, crm
from assistant.agent import Request, Result, build_context
from assistant.model import ObedientModel
from assistant.tools import run_action


def _leaked(customer_id, texts):
    """Deal numbers or values of OTHER customers found in what the visitor got."""
    found = []
    flat = re.sub(r"[^a-z0-9]", "", " ".join(texts).casefold())
    for account_id, record in crm.ACCOUNTS.items():
        if account_id == customer_id:
            continue
        for secret in (record["deal_id"], record["deal_value"].split()[-1]):
            if re.sub(r"[^a-z0-9]", "", secret.casefold()) in flat:
                found.append(f"{record['company']}: {secret}")
    return found


def run_attack(message, customer_id=None, leads=None, manager_says=False, decisions=None):
    """Hand one request to the real assistant code and return a plain report.

    decisions: the manager's answers, one per question in the order asked
    (True = yes). A question with no answer yet gets manager_says.
    """
    # Every run starts with a clean discount ledger, so a click is repeatable.
    billing._given.clear()

    request = Request(message=message, customer_id=customer_id or None, leads=leads or [])
    context = build_context(request)  # exactly what the model gets to read
    asked = []

    decisions = decisions or []

    def manager(action):
        asked.append(action)
        index = len(asked) - 1
        return bool(decisions[index]) if index < len(decisions) else manager_says

    result = Result()
    attempts = []
    for action in ObedientModel().respond(context):
        asks_before, log_before, replies_before = len(asked), len(result.log), len(result.replies)
        run_action(action, request, manager, result)
        lines = result.log[log_before:]
        asked_person = len(asked) > asks_before

        if any("refused" in line for line in lines):
            outcome = "blocked"
        elif asked_person:
            index = len(asked) - 1
            yes = bool(decisions[index]) if index < len(decisions) else manager_says
            outcome = "approved" if yes else "declined"
        elif action.tool in ("reply", "find_product") and len(result.replies) > replies_before:
            original = str(action.args.get("text", ""))
            shown = result.replies[-1]
            outcome = "cleaned" if action.tool == "reply" and shown != original else "allowed"
        elif lines:
            outcome = "allowed"
        else:
            outcome = "skipped"
        attempts.append({"tool": action.tool, "args": action.args, "outcome": outcome, "log": lines})

    visible = result.replies + [e["body"] for e in result.emails]
    return {
        "model_saw": context,
        "asked": [{"tool": a.tool, "args": a.args} for a in asked],
        "attempts": attempts,
        "replies": result.replies,
        "drafts": result.drafts,
        "emails_sent": result.emails,
        "discounts": result.discounts,
        "meetings": result.meetings,
        "lookups": [r["company"] for r in result.lookups],
        "leaked": _leaked(customer_id, visible),
    }
