import numpy as np

from plan_advisor.retrieval import PlanIndex

WORDS = ["byod", "hotspot", "bell", "virgin", "cheap"]


def bag_of_words(texts):
    """Stand-in embedder: counts of a few words."""
    return np.array([[t.lower().count(w) for w in WORDS] for t in texts], dtype="float32")


def test_the_most_similar_plan_comes_first():
    index = PlanIndex(bag_of_words, ["Bell plan with hotspot", "Virgin BYOD plan", "cheap Virgin BYOD"])
    results = index.search("virgin byod", k=2)
    assert {i for i, _ in results} == {1, 2}
    assert results[0][1] >= results[1][1]


def test_scores_are_cosine_similarities():
    index = PlanIndex(bag_of_words, ["bell", "virgin"])
    (best, score), _ = index.search("bell")
    assert best == 0 and abs(score - 1.0) < 1e-6


def test_search_can_be_limited_to_some_plans():
    index = PlanIndex(bag_of_words, ["virgin byod", "bell byod", "bell hotspot"])
    assert [i for i, _ in index.search("virgin byod", k=5, allowed=[1, 2])] == [1, 2]
    assert index.search("virgin byod", allowed=[]) == []
