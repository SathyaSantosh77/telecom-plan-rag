from pathlib import Path

from plan_advisor.plans import as_bool, describe, load_plans

CSV = Path(__file__).resolve().parents[1] / "telecom_plans.csv"


def test_all_125_plans_load():
    plans = load_plans(CSV)
    assert len(plans) == 125 and {p["Provider"] for p in plans} == {"Bell", "Virgin Plus", "Lucky"}


def test_false_strings_are_false():
    assert as_bool("FALSE") is False and as_bool("TRUE") is True and as_bool(True) is True


def test_description_of_a_financed_new_customer_plan():
    plan = {"Provider": "Bell", "Plan Name": "Elite Lite (New)", "Price": "60", "Data": "60GB",
            "BYOD": "FALSE", "Hotspot": "TRUE", "Notes": "New"}
    text = describe(plan)
    assert "device financing over 24 months" in text and "allows you to data-share" in text
    assert text.endswith("This plan is for new customers migrating from other service providers.")


def test_add_a_line_and_upgrade_notes():
    base = {"Provider": "Lucky", "Plan Name": "X", "Price": "30", "Data": "5GB", "BYOD": "TRUE", "Hotspot": "FALSE"}
    assert "adding a line on existing Lucky account" in describe(dict(base, Notes="Add-a-line"))
    assert "hardware upgrade customers only" in describe(dict(base, Notes="HUG"))


def test_the_plans_are_found_from_any_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert len(load_plans()) == 125
