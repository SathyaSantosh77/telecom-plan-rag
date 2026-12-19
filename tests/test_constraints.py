import pytest

from plan_advisor.constraints import Constraints, parse_constraints
from plan_advisor.plans import load_plans

PLANS = load_plans()


@pytest.mark.parametrize("question, expected", [
    ("best BYOD plan from Virgin Plus under $60", Constraints(("Virgin Plus",), 60.0, byod=True)),
    ("Bell or Lucky plans up to 45 dollars", Constraints(("Bell", "Lucky"), 45.0, price_inclusive=True)),
    ("student plan in Ontario with hotspot", Constraints(hotspot=True, region="Ontario", student=True)),
    ("device financing without hotspot", Constraints(byod=False, hotspot=False)),
    ("which plan is good for travelling?", Constraints()),
])
def test_limits_are_read_from_the_question(question, expected):
    assert parse_constraints(question) == expected


def test_a_data_amount_is_not_taken_for_a_price():
    assert parse_constraints("plans with up to 50GB").max_price is None
    assert parse_constraints("under 100 GB, below $40").max_price == 40.0


def test_under_excludes_the_price_itself_and_up_to_includes_it():
    plan = dict(PLANS[0], Price="60")
    assert not parse_constraints("under $60").allows(plan)
    assert parse_constraints("up to $60").allows(plan)


def test_plans_without_a_region_are_offered_in_every_region():
    allowed = [p for p in PLANS if parse_constraints("Bell in Quebec").allows(p)]
    assert any(p["Notes"] == "New" for p in allowed)
    assert not any("Ontario" in p["Notes"] for p in allowed)


def test_every_plan_that_passes_meets_all_limits():
    allowed = [p for p in PLANS if parse_constraints("Virgin BYOD under $50").allows(p)]
    assert allowed
    assert all(p["Provider"] == "Virgin Plus" and p["BYOD"] == "TRUE" and float(p["Price"]) < 50 for p in allowed)
