"""Measure how many retrieved plans really meet the limits stated in a question.

Usage:
    python evaluate_retrieval.py

Compares similarity search alone with similarity search after applying the limits (what ask.py does), on questions
that each state at least one limit. The expected limits are written out here by hand, not taken from the parser, so a
question the parser misreads lowers the score.
"""
from plan_advisor.advisor import PlanAdvisor
from plan_advisor.constraints import Constraints

QUESTIONS = [
    ("what are the best BYOD plans in Virgin plus below 60$", Constraints(("Virgin Plus",), 60, byod=True)),
    ("Bell plan with hotspot under $45", Constraints(("Bell",), 45, hotspot=True)),
    ("Lucky Mobile plan for less than $25", Constraints(("Lucky",), 25)),
    ("student plans in Ontario", Constraints(region="Ontario", student=True)),
    ("I want to finance a new phone with Bell in Quebec", Constraints(("Bell",), byod=False, region="Quebec")),
    ("bring your own phone plan in Alberta, at most $40",
     Constraints(max_price=40, price_inclusive=True, byod=True, region="Alberta")),
    ("Virgin student plan under $50", Constraints(("Virgin Plus",), 50, student=True)),
    ("plan with hotspot for under 40 dollars", Constraints(max_price=40, hotspot=True)),
    ("SmartPay plan from Virgin Plus in Ontario", Constraints(("Virgin Plus",), byod=False, region="Ontario")),
    ("prepaid Lucky plan for students in Quebec below $35", Constraints(("Lucky",), 35, region="Quebec",
                                                                       student=True)),
    ("I don't want to pay more than $30 a month", Constraints(max_price=30, price_inclusive=True)),
    ("Bell or Virgin plan up to $40 with hotspot",
     Constraints(("Bell", "Virgin Plus"), 40, price_inclusive=True, hotspot=True)),
]


def share_meeting_limits(advisor: PlanAdvisor, search) -> float:
    """Average share of the returned plans that meet the expected limits (0 for a question with no results)."""
    shares = []
    for question, expected in QUESTIONS:
        plans = [advisor.plans[i] for i, _ in search(question)]
        shares.append(sum(expected.allows(plan) for plan in plans) / len(plans) if plans else 0.0)
    return sum(shares) / len(shares)


def main() -> None:
    from sentence_transformers import SentenceTransformer

    advisor = PlanAdvisor(SentenceTransformer("all-MiniLM-L6-v2").encode)
    print(f"{len(QUESTIONS)} questions, top 5 plans each: share of plans that meet every limit")
    print(f"  similarity only:      {share_meeting_limits(advisor, advisor.index.search):.0%}")
    print(f"  limits + similarity:  {share_meeting_limits(advisor, advisor.find):.0%}")


if __name__ == "__main__":
    main()
