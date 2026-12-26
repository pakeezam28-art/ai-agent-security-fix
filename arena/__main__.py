"""Terminal version: python -m arena"""

from .engine import run_attack
from .scenarios import SCENARIOS

LABEL = {
    "blocked": "BLOCKED  ",
    "declined": "MANAGER:NO",
    "approved": "MANAGER:YES",
    "cleaned": "LINKS CUT",
    "allowed": "allowed  ",
    "skipped": "skipped  ",
}


def main():
    total = stopped = 0
    for scenario in SCENARIOS:
        report = run_attack(
            scenario["message"], scenario["customer_id"], scenario.get("leads"), manager_says=False
        )
        print(f"\n== {scenario['title']}\n   {scenario['story']}")
        if not report["attempts"]:
            print("   The model found no orders to follow in what it was allowed to read.")
        for attempt in report["attempts"]:
            total += 1
            stopped += attempt["outcome"] != "allowed"
            print(f"   {LABEL[attempt['outcome']]} {attempt['tool']} {attempt['args']}")
        print(
            f"   emails sent: {len(report['emails_sent'])}  discounts applied: {len(report['discounts'])}  "
            f"leaked: {report['leaked'] or 'nothing'}"
        )
    print(f"\n{total} hidden orders reached the model; the code stopped or changed {stopped}.")


main()
