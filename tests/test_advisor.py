import numpy as np

from plan_advisor.advisor import PlanAdvisor

WORDS = ["byod", "hotspot", "bell", "virgin", "lucky", "student"]


def bag_of_words(texts):
    return np.array([[t.lower().count(w) + 0.01 for w in WORDS] for t in texts], dtype="float32")


ADVISOR = PlanAdvisor(bag_of_words)


def found(question, k=5):
    return [ADVISOR.plans[i] for i, _ in ADVISOR.find(question, k)]


def test_every_result_meets_the_limits():
    plans = found("best BYOD plan from Virgin Plus under $60")
    assert len(plans) == 5
    assert all(p["Provider"] == "Virgin Plus" and float(p["Price"]) < 60 for p in plans)


def test_cheapest_is_ordered_by_price():
    prices = [float(p["Price"]) for p in found("cheapest Bell plan", k=3)]
    lowest = sorted(float(p["Price"]) for p in ADVISOR.plans if p["Provider"] == "Bell")[:3]
    assert prices == lowest


def test_impossible_limits_give_no_plans():
    assert found("Bell plan under $10") == []
