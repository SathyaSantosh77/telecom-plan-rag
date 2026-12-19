"""Ask the plan advisor a question.

Usage:
    python ask.py "best BYOD plan from Virgin Plus under $60"
    python ask.py --model google/flan-t5-small "..."     # a smaller answer model for a quick try

Downloads all-MiniLM-L6-v2 and the answer model on first use.
"""
import argparse

from plan_advisor.advisor import PlanAdvisor
from plan_advisor.prompt import build_prompt_within, clean_answer

EMBEDDER = "all-MiniLM-L6-v2"
ANSWER_MODEL = "MBZUAI/LaMini-Flan-T5-783M"   # the model used in the notebook
MAX_PROMPT_TOKENS = 512   # the input length Flan-T5 was trained with


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("question")
    parser.add_argument("--model", default=ANSWER_MODEL)
    parser.add_argument("-k", type=int, default=5, help="how many plans to give the answer model")
    parser.add_argument("--show-plans", action="store_true", help="also print the retrieved plans")
    args = parser.parse_args()

    from sentence_transformers import SentenceTransformer
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    advisor = PlanAdvisor(SentenceTransformer(EMBEDDER).encode)
    descriptions = advisor.descriptions
    hits = advisor.find(args.question, k=args.k)
    if not hits:
        print("No plan meets all the limits in that question. Try a higher price or fewer conditions.")
        return
    if args.show_plans:
        for i, score in hits:
            print(f"[{score:.2f}] {descriptions[i]}")
        print()
    # generate() directly instead of the "text2text-generation" pipeline, which transformers 5 removed
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model)
    prompt = build_prompt_within(args.question, [descriptions[i] for i, _ in hits],
                                 lambda text: len(tokenizer(text)["input_ids"]), MAX_PROMPT_TOKENS)
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
    output = model.generate(**inputs, max_new_tokens=100, do_sample=False)
    print(clean_answer(tokenizer.decode(output[0], skip_special_tokens=True)))


if __name__ == "__main__":
    main()
