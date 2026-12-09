# FRIDAY, Project 6: a small model that answers in my format

FRIDAY turns a student's request into a compact task card with a task, a time, and an estimated number of minutes. Students can scan the card and plan what to do next. This project builds a small data set and a LoRA patch intended to teach a language model to answer in that consistent three-line format.

## What is here

| File | Milestone | What it does | Lesson |
|---|---|---|---|
| `p6/fmt.py` | m1 | your format: a name, a pattern, three examples (TODO 1) | "Data is the model", the pattern card |
| `p6/data.py` | m3 | chats to `data/train.jsonl`, `val.jsonl`, `test.jsonl` (TODO 2, 3) | "Data is the model" |
| `train.ipynb` | m4 | the free GPU notebook: train, keep the best copy, publish (TODO A, B) | "Fine-tune on a free GPU" |
| `p6/model.py`, `serve.py` | m5 | the base model plus your patch, on your laptop | "A small patch on a big matrix" |
| `p6/server.py` | m5 | `/p6/format`, `/p6/answer`, `/p6/report` and the key check (TODO 6, 7) | your Project 1 server |
| `p6/evalkit.py`, `eval.py` | m6 | the 13-word leak check, the paired interval, `EVAL.md` (TODO 4, 5) | "Data is the model" |

Fill in the TODOs in number order and run the tests after each one: a red test names the TODO it waits for.
You still write `PLAN.md`, `docs/pipeline.png`, `DATA_CARD.md` and `EVAL.md`'s story yourself.

## Run the tests

```
python -m pip install -r requirements.txt
python -m pytest
```

They use a fake model, so they run anywhere, and GitHub runs them with the network off (`.github/workflows/tests.yml`).

## Build the cards

```
python -m p6.data chats.jsonl
```

`chats.jsonl` holds one `{"question", "answer", "source"}` per line, where `source` is `real` or `teacher`.
Aim for about 650 that pass your format check (draft more: some will fail it). Only about 1 in 10 lands in the
test pile, and m3 needs at least 50 there; `data/README.md` has the numbers.

## Train

Upload the three `data/*.jsonl` files to a free GPU notebook and run `train.ipynb` there, top to bottom.
Then download it with its outputs and commit it here as `train.ipynb`.

## Serve on this laptop

```
python -m pip install -r requirements.txt -r requirements-model.txt
python eval.py                 # writes EVAL.md and report.json
python serve.py                # FRIDAY on http://localhost:8000
cloudflared tunnel --url http://localhost:8000
```

Set `CONVERGE_VERIFIER_TOKEN` (the test key from the project page), `P6_BASE_MODEL` and `P6_ADAPTER` first, and
`P6_DATA_CARD_URL` (your `DATA_CARD.md` on GitHub) for `eval.py`. The base model defaults to the course's pick,
`Qwen/Qwen2.5-1.5B-Instruct` (licence `apache-2.0`); trained on another, set `P6_LICENSE` to its licence id too.
Never commit a key or a token.
