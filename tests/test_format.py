"""Your format check. Run from the folder that holds p6/:  python -m pytest"""
from p6 import fmt

WRONG = {
    "chatter before the card": "Sure thing!\nTASK: Swim class\nWHEN: Wednesday\nMINUTES: 45",
    "two cards": "TASK: Swim\nWHEN: Wednesday\nMINUTES: 45\nTASK: Shop\nWHEN: Friday\nMINUTES: 30",
    "an empty answer": "",
}


def test_the_three_examples_match_in_full():
    for example in fmt.EXAMPLES:
        assert fmt.matches(example), f"TODO 1 in p6/fmt.py: PATTERN should fully match the example {example!r}, but it doesn't."


def test_wrong_answers_are_refused():
    for what, answer in WRONG.items():
        assert not fmt.matches(answer), f"TODO 1 in p6/fmt.py: PATTERN must refuse {what}, but it matched {answer!r}. Use [^\\n]+ for one line's text."
