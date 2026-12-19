"""The prompt sent to the answer model, and cleaning of its output (same as the notebook)."""


def build_prompt(question: str, plan_descriptions) -> str:
    context = "\n".join(plan_descriptions)
    return (
        "You are a telecom assistant helping a user choose the best phone plan. "
        "Only include plans that match the question clearly. Be concise and friendly.\n\n"
        f"Plans:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer in full sentences:"
    )


def build_prompt_within(question: str, plan_descriptions, count_tokens, max_tokens: int) -> str:
    """build_prompt with as many plans, best first, as fit in max_tokens. Cutting the finished text instead would
    remove its end: the question itself."""
    plans = list(plan_descriptions)
    while len(plans) > 1 and count_tokens(build_prompt(question, plans)) > max_tokens:
        plans.pop()
    return build_prompt(question, plans)


def clean_answer(raw: str) -> str:
    """Small seq2seq models often repeat lines; keep each line once, in order."""
    lines = raw.strip().split("\n")
    return "\n".join(dict.fromkeys(lines))
