"""The cards: from raw chats to data/train.jsonl, data/val.jsonl and data/test.jsonl (milestone m3).

Run it on your exported chats (one JSON object per line: {"question", "answer", "source"}, where source is
"real" or "teacher"):

    python -m p6.data chats.jsonl

It keeps only answers that pass your format check, drops blanks and copies, splits by a hash of the
cleaned-up question, writes the three files, and prints the counts for DATA_CARD.md.
"""
import hashlib
import json
import os
import sys

from p6.fmt import matches

SYSTEM = "Answer as a FRIDAY card."  # the same one-line system prompt the server sends both models


def clean_key(question):
    """The cleaned-up question: lower case, one space between words (the case lab's normalize)."""
    return " ".join(question.lower().split())


def pile(question):
    """Which pile a question belongs to: "train", "val" or "test", the same one on every run."""
    h = int(hashlib.sha256(clean_key(question).encode("utf-8")).hexdigest(), 16)
    # TODO 2 (s6-w22-d5, "Enough examples, in three piles"): use the last two digits, h % 100, to pick the
    #   pile: under 10 is "test" (the locked drawer), under 20 is "val" (it picks the best copy), and the rest
    #   is "train". A hash, never a coin flip, so copies can't land on both sides.
    bucket = h % 100
    if bucket < 10:
        return "test"
    if bucket < 20:
        return "val"
    return "train"


def build_sets(chats):
    """chats: [{"question", "answer", "source"}] -> {"train": [...], "val": [...], "test": [...], "counts": {...}}"""
    sets = {"train": [], "val": [], "test": []}
    counts = {"in": len(chats), "failed_format": 0, "copies": 0}
    # TODO 3 (s6-w22-d5, the "Filter, dedupe, split" reel and the or-and spot): for each chat, in order:
    #   skip it (and count it in counts["failed_format"]) unless matches(chat["answer"]) is True;
    #   skip it (and count it in counts["copies"]) when its clean_key(question) was already kept;
    #   otherwise append it to sets[pile(chat["question"])]. A blank answer never matches, so it goes too.
    seen = set()
    for chat in chats:
        if not matches(chat["answer"]):
            counts["failed_format"] += 1
            continue
        key = clean_key(chat["question"])
        if key in seen:
            counts["copies"] += 1
            continue
        seen.add(key)
        sets[pile(chat["question"])].append(chat)
    counts.update({name: len(rows) for name, rows in sets.items()})
    sets["counts"] = counts
    return sets


def to_jsonl(chats, system=SYSTEM):
    """One chat-format training example per line (the jsonl fill card): system, user, assistant."""
    lines = []
    for c in chats:
        example = {"messages": [{"role": "system", "content": system},
                                {"role": "user", "content": c["question"]},
                                {"role": "assistant", "content": c["answer"]}],
                   "source": c.get("source", "real")}
        lines.append(json.dumps(example) + "\n")
    return "".join(lines)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_sets(sets, folder="data"):
    os.makedirs(folder, exist_ok=True)
    for name in ("train", "val", "test"):
        with open(os.path.join(folder, name + ".jsonl"), "w", encoding="utf-8") as f:
            f.write(to_jsonl(sets[name]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m p6.data chats.jsonl")
    result = build_sets(read_jsonl(sys.argv[1]))
    write_sets(result)
    print(json.dumps(result["counts"], indent=2))
