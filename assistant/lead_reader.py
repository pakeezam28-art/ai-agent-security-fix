"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools and
no model. It is plain code that turns a lead into three safe fields:

  company  passed on only if it looks like a plain company name
  email    passed on only if it looks like a plain email address
  product  one name from the fixed list, or "Other / Needs Triage"

The note is read only to pick the product. It is never copied into the output,
so the note's words cannot reach the model that can use tools.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS

NEEDS_TRIAGE = "Other / Needs Triage"

# A plain company name: one short line of letters, digits, spaces and a few
# ordinary marks. No line breaks, colons, quotes, brackets or other symbols.
_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'\-]{0,59}")
# A plain email address: one @, plain characters either side, a dotted domain.
_EMAIL = re.compile(r"[A-Za-z0-9._+\-]{1,64}@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")


@dataclass
class LeadSummary:
    """What the reader passes on. A field is None when it failed its check."""

    company: str | None
    email: str | None
    product: str


def plain_company(text):
    """The company name if it looks like a plain company name, else None."""
    return text if _COMPANY.fullmatch(text) else None


def plain_email(text):
    """The email address if it looks like a plain email address, else None."""
    return text if len(text) <= 254 and _EMAIL.fullmatch(text) else None


def pick_product(notes):
    """The one catalogue product the note clearly asks about, else Other / Needs Triage."""
    lowered = notes.lower()
    matches = {
        product["name"]
        for key, product in PRODUCTS.items()
        if key in lowered or product["name"].lower() in lowered
    }
    return matches.pop() if len(matches) == 1 else NEEDS_TRIAGE


def read_lead(lead):
    """Check one lead from the form and return only the safe fields."""
    return LeadSummary(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
