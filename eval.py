"""Base vs prompted vs tuned, on every locked test card (milestone m6). Writes EVAL.md and report.json,
which /p6/report serves.

    python eval.py          (needs the model libraries: requirements-model.txt)

The three arms: base with the short system prompt, prompted (base with your best long prompt: rules plus at
least two worked examples), and tuned (the patch, with the short system prompt). Each answer passes or fails
your format check. The leak check and the paired interval come from p6/evalkit.py (TODO 4 and 5).
"""
import json
import os
import sys

from p6 import fmt
from p6.data import SYSTEM, read_jsonl
from p6.evalkit import leaked, paired_ci

# Your best prompt from the memo in PLAN.md: the rules plus at least two worked examples.
BEST_PROMPT = SYSTEM + " Reply with exactly three lines and nothing else:\nTASK: <the task>\nWHEN: <the day or time>\nMINUTES: <a whole number>\n\nExample:\nTASK: Return library books\nWHEN: Thursday\nMINUTES: 10\n\nExample:\nTASK: Swim class\nWHEN: Wednesday\nMINUTES: 45"
SEED, ROUNDS = 22, 1000


def chat_text(row):
    """A test or training card as plain text: the question and the answer."""
    return row["messages"][-2]["content"] + "\n" + row["messages"][-1]["content"]


def evaluate(train_rows, test_rows, answer_fn, about):
    """answer_fn(messages, tuned) -> (text, prompt_tokens). about: base_model, license, adapter_url, data_card_url."""
    arms = {"base": (SYSTEM, False), "prompted": (BEST_PROMPT, False), "tuned": (SYSTEM, True)}
    passes = {name: [] for name in arms}
    tokens = {name: [] for name in arms}
    for row in test_rows:
        question = row["messages"][-2]["content"]
        for name, (system, tuned) in arms.items():
            text, n = answer_fn([{"role": "system", "content": system}, {"role": "user", "content": question}], tuned)
            passes[name].append(1 if fmt.matches(text) else 0)
            tokens[name].append(n)
    flagged, unchecked = leaked([chat_text(r) for r in train_rows], [chat_text(r) for r in test_rows])
    lo, hi = paired_ci(passes["prompted"], passes["tuned"], rounds=ROUNDS, seed=SEED)
    n = len(test_rows)
    return {
        **about,
        "test_cards": n,
        "train_cards": len(train_rows),
        "pass": {name: sum(p) for name, p in passes.items()},
        "prompt_tokens": {name: round(sum(t) / n, 1) for name, t in tokens.items()},
        "gap_tuned_minus_prompted": {"mean": (sum(passes["tuned"]) - sum(passes["prompted"])) / n,
                                     "ci95": [lo, hi], "rounds": ROUNDS, "seed": SEED},
        "leaked_test_cards": len(flagged),
        "unchecked_test_cards": len(unchecked),
    }


def write(report, md="EVAL.md", js="report.json"):
    with open(js, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    n, p, g = report["test_cards"], report["pass"], report["gap_tuned_minus_prompted"]
    lines = ["# Base vs prompted vs tuned", "", f"{n} locked test cards, {report['train_cards']} training cards.", "",
             "| arm | passes | prompt tokens (average) |", "|---|---|---|"]
    lines += [f"| {a} | {p[a]} of {n} | {report['prompt_tokens'][a]} |" for a in ("base", "prompted", "tuned")]
    lines += ["", f"Tuned minus prompted: {g['mean']:+.3f}, 95% paired interval {g['ci95'][0]:+.3f} to {g['ci95'][1]:+.3f} "
              f"({g['rounds']} rounds, seed {g['seed']}).",
              f"Leaked test cards (13-word overlap): {report['leaked_test_cards']}. Too short to check: {report['unchecked_test_cards']}.", ""]
    with open(md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    from p6 import model
    # The report names your base model's licence id (P6_LICENSE in p6/model.py: the same id as your model card's
    # license: line) and where anyone can read your data card, for example
    # https://github.com/your-name/your-repo/blob/main/DATA_CARD.md
    data_card_url = os.environ.get("P6_DATA_CARD_URL", "")
    if not data_card_url.startswith("https://"):
        sys.exit("Set P6_DATA_CARD_URL to your DATA_CARD.md's public https:// address first.")
    about = {"base_model": model.BASE_MODEL, "license": model.LICENSE,
             "adapter_url": model.ADAPTER_URL, "data_card_url": data_card_url}
    report = evaluate(read_jsonl("data/train.jsonl"), read_jsonl("data/test.jsonl"), model.load(), about)
    write(report)
    print(json.dumps(report, indent=2))
