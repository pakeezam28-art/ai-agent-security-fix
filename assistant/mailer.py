"""The mail system.

send_approved() is the only code that sends mail. It is not one of the
assistant's tools, so nothing the model writes can name it. The send_email
tool calls it only after a person has said yes to a draft.
"""


def send_approved(draft, result):
    """Send a draft that a person has approved."""
    result.emails.append(draft)
    result.log.append(f"send_email: approved and sent to {draft['to']}")
