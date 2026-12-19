from plan_advisor.prompt import build_prompt, build_prompt_within, clean_answer


def test_prompt_contains_the_plans_and_the_question_in_order():
    prompt = build_prompt("cheapest BYOD plan?", ["plan A", "plan B"])
    assert prompt.index("plan A") < prompt.index("plan B") < prompt.index("Question: cheapest BYOD plan?")
    assert prompt.endswith("Answer in full sentences:")


def test_repeated_lines_are_removed_in_order():
    assert clean_answer("A\nB\nA\nC\nB\n") == "A\nB\nC"


def test_the_last_plans_are_dropped_when_the_prompt_is_too_long():
    def count(text):
        return len(text.split())

    limit = count(build_prompt("cheapest?", ["plan one", "plan two"]))
    prompt = build_prompt_within("cheapest?", ["plan one", "plan two", "plan three"], count, limit)
    assert "plan two" in prompt and "plan three" not in prompt
    assert prompt.endswith("Question: cheapest?\nAnswer in full sentences:")
