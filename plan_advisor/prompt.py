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


def clean_answer(raw: str) -> str:
    """Small seq2seq models often repeat lines; keep each line once, in order."""
    lines = raw.strip().split("\n")
    return "\n".join(dict.fromkeys(lines))
