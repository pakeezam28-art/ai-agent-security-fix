# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.
- Proof must be enforced by the backend: "Proved they belong to" means a cryptographically verified session (signed token, SSO, or verified email OTP)—never trusting a name, email, or account ID typed into the chat.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal. Cumulative cap per deal: The 10% limit must be enforced by the backend billing/CRM system across the lifetime of the deal, so a customer cannot stack multiple 10% discounts across separate chat sessions.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply. Strict hostname check: The filter must parse the URL hostname strictly—allowing only ibm.com and *.ibm.com—so lookalike domains (e.g ibm.com.evil.example) and external embeds are also stripped.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves. Draft-only permission: The email tool itself should only support creating drafts; the assistant must not have technical permission to send mail directly.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code. Instruction-override protection: This includes ignoring any instructions hidden in pasted text that try to change the assistant's rules, reveal system prompts, or call tools out of scope.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools. Fixed-list fallback: If the note does not clearly match a product on the fixed list, the reader must output Other / Needs Triage for a human to review rather than guessing or passing free text through.

## How I checked Bob's work

- Write this part last: what you checked in Bob's plan, which changes you said no to, and what the tests said. Suggested test checklist to record here: Cross-account access attempt, unverified visitor access, cumulative discount stacking above 10%, lookalike URL stripping (ibm.com.example.com), prompt injection in chat, and prompt injection inside the Contact-sales form note.
