"""The cards (milestone m3). The first tests check p6/data.py with made-up chats; the last ones check your real
data/*.jsonl files once they exist."""
import os

import pytest

from p6.data import build_sets, clean_key, pile, read_jsonl
from p6.fmt import matches

CARD = "TASK: Swim class\nWHEN: Wednesday\nMINUTES: 45"
QUESTIONS = [f"Plan errand number {i} for me" for i in range(200)]


def test_the_split_is_three_way_and_stable():
    piles = [pile(q) for q in QUESTIONS]
    assert set(piles) == {"train", "val", "test"}, f"TODO 2 in p6/data.py: pile() should give train, val and test, but it gave only {sorted(set(piles))}."
    assert piles.count("test") < piles.count("train") and piles.count("val") < piles.count("train"), "TODO 2: about 80% train, 10% val and 10% test."
    assert pile("  Plan ERRAND number 3 for me ") == pile("plan errand number 3 for me"), "TODO 2: pile() must hash clean_key(question), so a copy lands in the same pile."


def test_build_sets_keeps_only_cards_and_drops_copies():
    chats = [{"question": "Swim?", "answer": CARD, "source": "real"},
             {"question": "  swim? ", "answer": CARD, "source": "real"},
             {"question": "Shop?", "answer": "Sure thing! " + CARD, "source": "teacher"},
             {"question": "Nothing?", "answer": "", "source": "real"}]
    sets = build_sets(chats)
    kept = sets["train"] + sets["val"] + sets["test"]
    assert [c["question"] for c in kept] == ["Swim?"], f"TODO 3 in p6/data.py: only the first Swim? card should be kept, but these were: {[c['question'] for c in kept]}."
    assert sets["counts"]["copies"] == 1 and sets["counts"]["failed_format"] == 2, f"TODO 3: count 1 copy and 2 failed cards (chatter and blank), got {sets['counts']}."
    assert kept[0] in sets[pile("Swim?")], "TODO 3: each kept chat goes in sets[pile(question)]."


DATA = os.path.join(os.path.dirname(__file__), "..", "data")
have_data = all(os.path.exists(os.path.join(DATA, n + ".jsonl")) for n in ("train", "val", "test"))


@pytest.mark.skipif(not have_data, reason="no data/*.jsonl yet: run python -m p6.data chats.jsonl")
def test_real_data_every_card_passes_and_no_question_is_on_two_sides():
    rows = {n: read_jsonl(os.path.join(DATA, n + ".jsonl")) for n in ("train", "val", "test")}
    n_train, n_test = len(rows["train"]), len(rows["test"])
    assert n_train >= 200 and n_test >= 50, (
        f"m3 needs at least 200 training and 50 test cards; you have {n_train} and {n_test}. Only about 1 card in 10 "
        f"lands in test, so aim for about 650 that pass your check: add requests and run python -m p6.data again "
        f"(the hash keeps every old card in its pile).")
    seen = {}
    for name, part in rows.items():
        for r in part:
            assert matches(r["messages"][-1]["content"]), f"a card in data/{name}.jsonl fails your format check"
            key = clean_key(r["messages"][-2]["content"])
            assert seen.setdefault(key, name) == name, f"the question {key!r} is in both {seen[key]} and {name}"
