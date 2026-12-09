"""Your format: the one habit Project 6 teaches a small model. GET /p6/format serves these three values.

The decks use FRIDAY's three-line task card. Keep it, or design your own (a recipe card, a revision
flashcard, a one-line expense entry): it only has to be checkable by a script.
"""
import re

NAME = "FRIDAY task card"  # rename it if you design your own format

# TODO 1 (s6-w22-d5 "Data is the model", the pattern card; regular expressions are from week 6):
#   write PATTERN, a regular expression that a correct answer matches IN FULL with re.fullmatch.
#   Our checker matches with re.DOTALL, where . also matches a line break, so use [^\n]+ for the text on
#   one line, or one pattern can swallow two cards. \d+ is one or more digits, \n is a line break.
#   It must refuse chatter before the card ("Sure thing!"), two cards, and an empty answer.
PATTERN = r"TASK: [^\n]+\nWHEN: [^\n]+\nMINUTES: \d+"

# Three answers that match PATTERN in full. Change them if you change the format.
EXAMPLES = [
    "TASK: Return library books\nWHEN: Thursday\nMINUTES: 10",
    "TASK: Swim class\nWHEN: Wednesday\nMINUTES: 45",
    "TASK: Call the dentist\nWHEN: Monday morning\nMINUTES: 5",
]


def matches(answer):
    """True when the whole answer is one correct card, the way the checker tests it."""
    return re.fullmatch(PATTERN, answer.strip(), re.DOTALL) is not None
