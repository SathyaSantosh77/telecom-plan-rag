from plan_advisor.prompt import build_prompt, clean_answer


def test_prompt_contains_the_plans_and_the_question_in_order():
    prompt = build_prompt("cheapest BYOD plan?", ["plan A", "plan B"])
    assert prompt.index("plan A") < prompt.index("plan B") < prompt.index("Question: cheapest BYOD plan?")
    assert prompt.endswith("Answer in full sentences:")


def test_repeated_lines_are_removed_in_order():
    assert clean_answer("A\nB\nA\nC\nB\n") == "A\nB\nC"
