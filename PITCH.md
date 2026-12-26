# Attack Arena

**A live page that shows an AI sales assistant being attacked, and the code that stops every attack.**

## Who it is for

- **Security and risk teams** at companies that want to put an AI assistant in front of customers and must prove it is safe first.
- **Sales-operations leads** who want AI speed on discounts and email, without losing control of either.
- **Engineers and hiring managers** who want to see how an AI agent is made safe by design, not by a stricter prompt.

## What it is worth to them

- **Proof, not promises.** The AI model in the arena is the worst case: it obeys every hidden order it finds. The assistant's code still stops each attack. A real model that gets tricked cannot do more damage than this one.
- **Money stays under control.** Discounts above 10% always go to a sales manager, and the backend keeps the running total, so opening new chats cannot stack discounts.
- **Customer data stays private.** A visitor can only read, book or discount their own account. Another customer's deal never leaves.
- **No surprise emails.** The assistant can only write drafts. A person approves every email before it is sent.
- **A clear demo for buyers and auditors.** One click fires six attacks and shows what the model tried, what the code did, and a scoreboard.

## What is in it

- The assistant's safety layer: ownership checks, a discount cap, draft-only email, an ibm.com-only link filter, and a tool-less reader for the Contact-sales form.
- `arena/`: the attack engine, six ready-made attacks, a terminal runner and a one-page web UI.
- A manager's desk on the page: every email or discount above 10% waits for an Approve or Reject click, and each click is written to an audit trail.

Run it: `.\.venv\Scripts\python -m arena.web`, then open http://127.0.0.1:8000. Terminal version: `.\.venv\Scripts\python -m arena`.

## Honest limits

- The AI model is a stand-in, not a real one. The tests and the arena prove the code gates, not how a real model behaves.
- All companies, people and deals are invented. The billing record lives in memory; a real system needs a database behind it.
- Checking who the visitor is (login, SSO) belongs to the web layer outside this repository.
