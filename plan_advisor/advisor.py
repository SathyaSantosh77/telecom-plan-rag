"""Choosing the plans for a question: apply its hard limits, then rank what is left."""
from .constraints import parse_constraints
from .plans import describe, load_plans
from .retrieval import PlanIndex

CHEAP_WORDS = ("cheapest", "lowest price", "least expensive")


class PlanAdvisor:
    def __init__(self, embed, plans=None):
        self.plans = load_plans() if plans is None else list(plans)
        self.descriptions = [describe(plan) for plan in self.plans]
        self.index = PlanIndex(embed, self.descriptions)

    def find(self, question: str, k: int = 5) -> list[tuple[int, float]]:
        """[(plan index, similarity)] of up to k plans that meet every limit in the question. "Cheapest" questions
        are ordered by price, all others by similarity. Empty when no plan qualifies."""
        constraints = parse_constraints(question)
        allowed = [i for i, plan in enumerate(self.plans) if constraints.allows(plan)]
        if any(word in question.lower() for word in CHEAP_WORDS):
            ranked = self.index.search(question, k=len(self.plans), allowed=allowed)
            return sorted(ranked, key=lambda hit: float(self.plans[hit[0]]["Price"]))[:k]
        return self.index.search(question, k=k, allowed=allowed)
