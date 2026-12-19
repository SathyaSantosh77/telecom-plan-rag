"""Loading telecom_plans.csv and turning each plan into the sentence that gets embedded (same text as the notebook)."""
import csv
from pathlib import Path

PLANS_CSV = Path(__file__).resolve().parents[1] / "telecom_plans.csv"

TRUE_WORDS = {"true", "yes", "1"}


def as_bool(value) -> bool:
    """CSV booleans: "TRUE"/"FALSE" strings must not count as truthy just because they are non-empty."""
    return value if isinstance(value, bool) else str(value).strip().lower() in TRUE_WORDS


def load_plans(path=PLANS_CSV):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def describe(plan: dict) -> str:
    if plan["Notes"] == "New":
        customer_note = "new customers migrating from other service providers"
    elif plan["Notes"] == "Add-a-line":
        customer_note = f"adding a line on existing {plan['Provider']} account"
    else:
        customer_note = "hardware upgrade customers only"
    return (
        f"{plan['Provider']} offers a plan "
        f"{plan['Plan Name']} for the price of ${plan['Price']} a month, which includes {plan['Data']} "
        f"data with {'BYOD' if as_bool(plan['BYOD']) else 'device financing over 24 months'} and "
        f"{'allows you to data-share with Hotspot' if as_bool(plan['Hotspot']) else 'does not include data-share with Hotspot'}. "
        f"This plan is for {customer_note}."
    )
