"""The proof (milestone m6): the leak check, the paired interval, and eval.py's report, with a fake model."""
import eval as p6eval
from p6.evalkit import leaked, paired_ci

LONG = "please plan my whole saturday morning with the swim class first then the library and then the big shop"


def test_leaked_flags_a_copied_card_and_lists_short_ones():
    flagged, unchecked = leaked(["notes: " + LONG + " thanks"], [LONG, "a completely different request about the dentist on monday at nine in the morning please", "short one"])
    assert flagged == [0], f"TODO 4 in p6/evalkit.py: test card 0 copies a training chat and must be flagged, got flagged={flagged}."
    assert unchecked == [2], f"TODO 4: a card shorter than 13 words can't be checked; list it as unchecked, got unchecked={unchecked}."


def test_paired_ci_is_seeded_and_sees_a_real_gap():
    prompted = [1] * 30 + [0] * 30
    tuned = [1] * 55 + [0] * 5
    lo, hi = paired_ci(prompted, tuned, rounds=1000, seed=0)
    assert 0 < lo < hi, f"TODO 5 in p6/evalkit.py: tuned is clearly better here, so the interval should be above zero, got ({lo}, {hi})."
    assert (lo, hi) == paired_ci(prompted, tuned, rounds=1000, seed=0), "TODO 5: the same seed must give the same interval."
    lo2, hi2 = paired_ci([1, 0] * 30, [1, 0] * 30, rounds=1000, seed=0)
    assert lo2 <= 0 <= hi2, f"TODO 5: two arms with the same answers have no gap, so the interval should include zero, got ({lo2}, {hi2})."


def test_the_report_has_every_field_the_contract_needs():
    card = "TASK: Swim class\nWHEN: Wednesday\nMINUTES: 45"
    row = lambda q: {"messages": [{"role": "system", "content": "s"}, {"role": "user", "content": q}, {"role": "assistant", "content": card}]}
    test_rows = [row(f"test request number {i}") for i in range(60)]

    def fake(messages, tuned):  # tuned always answers in the format; base never; prompted half the time
        q = messages[-1]["content"]
        good = tuned or (len(messages[0]["content"]) > 100 and int(q.split()[-1]) % 2 == 0)
        return (card if good else "Sure! " + card), len(messages[0]["content"]) // 4

    r = p6eval.evaluate([row("train one")], test_rows, fake, {"base_model": "b", "license": "apache-2.0", "adapter_url": "https://huggingface.co/x/y", "data_card_url": "u"})
    assert r["pass"]["tuned"] == 60 and r["pass"]["base"] == 0, f"TODO 1 first: the format check decides every pass, got {r['pass']}."
    assert r["gap_tuned_minus_prompted"]["ci95"][0] > 0 and r["gap_tuned_minus_prompted"]["rounds"] >= 1000, f"TODO 5: the report's interval, got {r['gap_tuned_minus_prompted']}."
    assert r["leaked_test_cards"] == 0 and r["prompt_tokens"]["tuned"] < r["prompt_tokens"]["prompted"], f"the leak count and the prompt lengths, got {r}."
