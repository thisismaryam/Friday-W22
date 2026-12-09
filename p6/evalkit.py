"""The proof (milestone m6): the 13-word leak check and the paired bootstrap interval. eval.py uses both."""
import random
import re


def words(text):
    """Lower case, letters and digits only, so both sides are cleaned the same way."""
    return re.findall(r"[a-z0-9]+", text.lower())


def ngrams(ws, n=13):
    """Every run of n words in a row, as a set of tuples."""
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def leaked(train_texts, test_texts, n=13, limit=0.5):
    """-> (flagged, unchecked): positions of test texts that leaked, and of those too short to check."""
    flagged, unchecked = [], []
    # TODO 4 (s6-w22-d5, "The 13-word leak check"): put every n-gram of every training text in one set.
    #   Then, for each test text (use enumerate for its position): no n-grams at all means it goes in
    #   unchecked; otherwise its share is how many of its n-grams are in the set, divided by how many it has,
    #   and a share of limit or more means it goes in flagged.
    training_ngrams = set()
    for text in train_texts:
        training_ngrams.update(ngrams(words(text), n))
    for position, text in enumerate(test_texts):
        test_ngrams = ngrams(words(text), n)
        if not test_ngrams:
            unchecked.append(position)
        elif len(test_ngrams & training_ngrams) / len(test_ngrams) >= limit:
            flagged.append(position)
    return flagged, unchecked


def paired_ci(prompted, tuned, rounds=1000, seed=0):
    """95% interval for the mean of tuned[i] - prompted[i] (1 = pass, 0 = fail) over the same test cards."""
    if len(prompted) != len(tuned):
        raise ValueError("paired scores must come from the same test cards")
    rng = random.Random(seed)  # seeded: the same interval on every run
    n = len(prompted)
    gaps = []
    # TODO 5 (s6-w22-d5, "Is tuned really better? The paired interval"): repeat rounds times: draw ONE
    #   idx = rng.choices(range(n), k=n), and append the mean of tuned[i] - prompted[i] over those i.
    #   Then sort gaps and return (gaps[round(rounds * 0.025)], gaps[round(rounds * 0.975) - 1]).
    for _ in range(rounds):
        idx = rng.choices(range(n), k=n)
        gaps.append(sum(tuned[i] - prompted[i] for i in idx) / n)
    gaps.sort()
    return gaps[round(rounds * 0.025)], gaps[round(rounds * 0.975) - 1]
