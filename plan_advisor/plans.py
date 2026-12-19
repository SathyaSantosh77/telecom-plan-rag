"""Loading telecom_plans.csv and turning each plan into the sentence that gets embedded."""
import csv
from pathlib import Path

PLANS_CSV = Path(__file__).resolve().parents[1] / "telecom_plans.csv"

TRUE_WORDS = {"true", "yes", "1"}
REGIONS = ("Ontario", "Quebec", "Alberta")


def as_bool(value) -> bool:
    """CSV booleans: "TRUE"/"FALSE" strings must not count as truthy just because they are non-empty."""
    return value if isinstance(value, bool) else str(value).strip().lower() in TRUE_WORDS


def load_plans(path=PLANS_CSV):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def customer_note(plan: dict) -> str:
    """Who the plan is for, from its Notes: "New", "Add-a-line", "HUG" (hardware upgrade), or parts separated by "|"
    such as "Expanded | Student | Ontario"."""
    notes = [part.strip() for part in plan["Notes"].split("|")]
    if notes == ["New"]:
        return "new customers migrating from other service providers"
    if notes == ["Add-a-line"]:
        return f"adding a line on existing {plan['Provider']} account"
    if notes == ["HUG"]:
        return "hardware upgrade customers only"
    who = "students" if "Student" in notes else "all customers"
    region = next((part for part in notes if part in REGIONS), None)
    text = f"{who} in {region}" if region else who
    for label, extra in (("Promo", "as a promotion"), ("Limited Offer", "as a limited offer"),
                         ("Auto Top-Up bonus", "with an Auto Top-Up bonus")):
        if label in notes:
            text += f" {extra}"
    return text


def describe(plan: dict) -> str:
    return (
        f"{plan['Provider']} offers a plan "
        f"{plan['Plan Name']} for the price of ${plan['Price']} a month, which includes {plan['Data']} "
        f"data with {'BYOD' if as_bool(plan['BYOD']) else 'device financing over 24 months'} and "
        f"{'allows you to data-share with Hotspot' if as_bool(plan['Hotspot']) else 'does not include data-share with Hotspot'}. "
        f"This plan is for {customer_note(plan)}."
    )
