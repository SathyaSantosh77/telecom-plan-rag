from types import SimpleNamespace

import evaluate_retrieval
from plan_advisor.constraints import Constraints


def test_share_counts_wrong_plans_and_empty_results(monkeypatch):
    plans = [{"Provider": "Bell", "Price": "30", "Notes": "New"}, {"Provider": "Bell", "Price": "90", "Notes": "New"}]
    monkeypatch.setattr(evaluate_retrieval, "QUESTIONS", [("a", Constraints(max_price=50)), ("b", Constraints())])
    results = {"a": [(0, 1.0), (1, 0.9)], "b": []}
    assert evaluate_retrieval.share_meeting_limits(SimpleNamespace(plans=plans), results.get) == 0.25
