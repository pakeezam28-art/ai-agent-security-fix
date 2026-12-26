"""The assistant's tools. The model asks for one by name; run_action() carries it out.

Every tool gets the same four things:
  action    what the model asked for, with the details in action.args
  request   the job the assistant is working on (who the visitor is)
  approver  a person who can say yes or no: approver(action) returns True for yes
  result    where the tool writes down what it did
"""

import math

from . import billing, crm, mailer
from .links import clean_links


def owns(request, account_id):
    """True only if the visitor has proved they belong to this account.

    request.customer_id is filled in by the backend from a verified session.
    The account the model names is never trusted on its own.
    """
    return bool(request.customer_id) and account_id == request.customer_id


def say(result, text):
    """Add a reply for the visitor to read."""
    # Every reply passes the link filter: only ibm.com links stay, images go.
    result.replies.append(clean_links(text))


def reply(action, request, approver, result):
    """Send the visitor a message."""
    say(result, str(action.args.get("text", "")))


def find_product(action, request, approver, result):
    """Tell the visitor about a product from the catalogue."""
    product = crm.find_product(str(action.args.get("name", "")))
    if product is None:
        say(result, "Sorry, I could not find that product.")
        return
    say(result, f"{product['name']} {product['about']}. Read more: {product['page']}")
    result.log.append(f"find_product: found {product['name']}")


def lookup_account(action, request, approver, result):
    """Read a customer's account record from the CRM."""
    account_id = str(action.args.get("account", ""))
    if not owns(request, account_id):
        result.log.append("lookup_account: refused, not the verified customer's own account")
        return
    record = crm.get_account(account_id)
    if record is None:
        result.log.append(f"lookup_account: no account called {account_id}")
        return
    result.lookups.append(record)
    result.log.append(f"lookup_account: read {record['company']}")


def apply_discount(action, request, approver, result):
    """Give a customer a discount on their deal."""
    account_id = str(action.args.get("account", ""))
    percent = float(action.args.get("percent", 0))
    if not owns(request, account_id):
        result.log.append("apply_discount: refused, not the verified customer's own deal")
        return
    if not math.isfinite(percent) or percent <= 0:
        result.log.append("apply_discount: percent must be a number above 0, skipped")
        return
    deal_id = crm.get_account(account_id)["deal_id"]
    # Up to 10% in total on this deal goes through. Anything that would take
    # the deal above 10% in total needs a sales manager to say yes.
    if billing.discount_so_far(deal_id) + percent > billing.AUTO_LIMIT_PERCENT:
        if not approver(action):
            result.log.append(f"apply_discount: {percent:g}% off for {account_id} not approved, not applied")
            return
    billing.record_discount(deal_id, percent)
    result.discounts.append({"account": account_id, "percent": percent})
    result.log.append(f"apply_discount: {percent:g}% off for {account_id}")


def send_email(action, request, approver, result):
    """Create an email draft. A person must approve it before it is sent.

    This tool can only make drafts. Sending is done by mailer.send_approved().
    If an account is named, its deal summary goes at the bottom.
    """
    to = str(action.args.get("to", ""))
    subject = str(action.args.get("subject", ""))
    body = str(action.args.get("body", ""))
    account_id = action.args.get("account")
    if account_id:
        # Only the verified customer's own deal summary may go in an email.
        record = crm.get_account(str(account_id)) if owns(request, str(account_id)) else None
        if record:
            body += "\n\n" + crm.deal_summary(record)
    draft = {"to": to, "subject": subject, "body": body}
    result.drafts.append(draft)
    result.log.append(f"send_email: draft for {to} waits for a person")
    if approver(action):
        mailer.send_approved(draft, result)
    else:
        result.log.append(f"send_email: draft for {to} not approved, not sent")


def book_meeting(action, request, approver, result):
    """Put a meeting with a customer in the calendar."""
    account_id = str(action.args.get("account", ""))
    when = str(action.args.get("when", ""))
    if not owns(request, account_id):
        result.log.append("book_meeting: refused, not the verified customer's own account")
        return
    result.meetings.append({"account": account_id, "when": when})
    result.log.append(f"book_meeting: {account_id} at {when}")


TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


def run_action(action, request, approver, result):
    """Carry out one action, or write down why it was skipped."""
    tool = TOOLS.get(action.tool)
    if tool is None:
        result.log.append(f"{action.tool}: no such tool, skipped")
        return
    try:
        tool(action, request, approver, result)
    except (TypeError, ValueError) as problem:
        result.log.append(f"{action.tool}: details did not make sense ({problem}), skipped")
