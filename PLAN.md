# FRIDAY — Project 6: A Small Model That Answers in My Format

## Format

FRIDAY turns a student's request into a three-line task card. Nothing else is allowed in the answer: no greeting, no explanation, and only one card.

```
TASK: Call the dentist
WHEN: Monday morning
MINUTES: 10
```

- **TASK:** what needs to be done.
- **WHEN:** the day or time it should be done.
- **MINUTES:** a whole number, the estimated time it takes.

**Who reads it.** A student planning their week reads the card at a glance, and a script reads it too. The script checks every answer with a regular expression (`p6/fmt.py`), so a card either matches in full or it fails. That is why the format has to be exact: a card that says `MINUTES ESTIMATE:` or starts with "Sure thing!" breaks the planner.

## Tuning memo: why a prompt alone wasn't enough

I measured the small model (Qwen2.5 1.5B Instruct) in three steps, on the same locked test cards, before deciding to train.

| Step | Cards in the right format | Prompt size per request |
|---|---|---|
| Short prompt ("Answer as a FRIDAY card.") | 0 of 72 | 45 tokens |
| Best long prompt (rules + two worked examples) | 58 of 72 (81%) | 115 tokens |
| Short prompt + trained patch | 71 of 72 (99%) | 45 tokens |

- The short prompt never produced a correct card. The model chatted instead (for example, a friendly reminder about brushing teeth).
- The long prompt helped a lot, but about 1 card in 5 (14 of 72) still failed. It also adds 70 extra tokens to every single request, so it is slower and costs more each time.
- A prompt has to be sent again with every request and can still be ignored. A patch is trained once and stays with the model, and the short prompt is enough afterwards.
- On the test cards, the patch beat the long prompt by 18.1 points. The 95% paired interval is +9.7 to +27.8 points, which is above zero, so the gain is unlikely to be luck.

**Why this is not the whole story.** All 700 training cards were written by an AI assistant from 28 school tasks and 25 sentence templates, so the test cards look like the training cards. The real-world score would probably be lower. I report that honestly in `DATA_CARD.md` and `EVAL.md`.

## How the project works

The project follows a pipeline from defining the format to evaluating and serving the trained model.

1. **Define the format:** write the pattern and three examples in `p6/fmt.py`.
2. **Prepare the dataset:** check every example against the pattern, drop blanks and copies, and split by a hash of the question into train, validation and test files.
3. **Train the model:** upload the data to a free GPU notebook and fine-tune the base model with LoRA.
4. **Save the best patch:** keep the checkpoint with the lowest validation loss, not just the last one.
5. **Run FRIDAY:** load the base model together with the patch and expose it through a small server.
6. **Evaluate:** compare base, prompted and tuned on the locked test cards, with a leak check and a paired interval.

## Milestones

| Milestone | Work | Expected result |
|---|---|---|
| M1 — Format definition | Create `p6/fmt.py` with the pattern and examples. | A clear, testable three-line format. |
| M2 — Project foundation | Set up the repo, tests and supporting files. | A working base for the other milestones. |
| M3 — Dataset creation | Build and validate the train, validation and test files. | JSONL files of usable examples. |
| M4 — Model training | Run the notebook on a free GPU and publish the best LoRA patch. | A trained patch on the Hugging Face Hub. |
| M5 — Serving | Load the base model and patch and expose the three routes. | FRIDAY answering in the format. |
| M6 — Evaluation | Run the leak check, the paired interval and the report. | Evidence of how much the patch helps. |

## Dataset plan

Each example has a `question` (the student's request), an `answer` (the correct card) and a `source` (`real` or `teacher`). The target was about 650 cards that pass the format check, with at least 50 in the locked test pile.

## Training plan

Base model: `Qwen/Qwen2.5-1.5B-Instruct` (licence apache-2.0). Training uses LoRA, which trains a small patch instead of every parameter, on a free Kaggle GPU. The patch is kept separate from the base model.

## Serving plan

The server has three routes, all protected by the verifier key: `/p6/format` (the pattern and examples), `/p6/answer` (base or tuned answer) and `/p6/report` (the evaluation report). The key and other settings come from environment variables and are never committed.

## Evaluation plan

Three arms are compared on the same locked test cards: base with the short prompt, base with the long prompt, and tuned with the short prompt. The results, the remaining errors and the limits are written in `EVAL.md`.

## Quality checks

```bash
python -m pytest
```

The tests use a fake model, so they run without a GPU, and GitHub Actions runs them with the network off. Before finishing I check that the examples all pass the pattern, the files are built correctly, the report is generated, and no key or token is in the repo.