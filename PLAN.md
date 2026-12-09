

# FRIDAY — Project 6: A Small Model That Answers in My Format

## Project goal

The goal of this project is to teach FRIDAY to turn a student's request into a compact task card with three pieces of information:

- **TASK:** What needs to be done.
- **TIME:** When the task should be done.
- **MINUTES:** How long it is expected to take.

Instead of asking a large language model to follow a long set of formatting instructions every time, I want to train a small model to produce this format more consistently using a LoRA fine-tuning patch.

The project explores how data, prompt instructions, and fine-tuning affect a model's ability to follow a specific output format.

## How the project works

The project follows a pipeline from defining the format to evaluating and serving the trained model.

1. **Define the format:** Create a format specification with a name, a pattern, and three examples. This establishes exactly how FRIDAY should structure its task cards.
2. **Prepare the dataset:** Convert question-and-answer examples into training, validation, and test JSONL files. Check each example against the required format before including it.
3. **Train the model:** Upload the dataset to a free GPU notebook and fine-tune the selected base model using LoRA.
4. **Save the best patch:** Use validation results to keep the best training checkpoint rather than automatically choosing the final one.
5. **Run FRIDAY locally:** Load the original base model together with the trained adapter and expose the formatting functionality through a local server.
6. **Evaluate the results:** Compare the base model, the base model with a longer prompt, and the tuned model. Check formatting accuracy and possible data leakage.

## Milestones

| Milestone | Work | Expected result |
|---|---|---|
| M1 — Format definition | Create `p6/fmt.py` with the required pattern and examples. | A clear, testable three-line format. |
| M2 — Project foundation | Prepare the project structure and supporting files. | A working foundation for the remaining milestones. |
| M3 — Dataset creation | Build and validate the training, validation, and test datasets. | JSONL files containing usable examples. |
| M4 — Model training | Run the training notebook on a free GPU and save the best LoRA adapter. | A trained patch ready for local use. |
| M5 — Local serving | Load the base model and adapter, then expose the required API endpoints. | FRIDAY running locally with formatting and reporting endpoints. |
| M6 — Evaluation | Run the leak check, calculate the paired interval, and generate the evaluation report. | Evidence showing how much the patch improves formatting. |

## Dataset plan

The dataset is an important part of this project because the model learns from the examples it receives.

The examples are stored in JSONL format and contain:

- `question`: The student's original request.
- `answer`: The expected task-card response.
- `source`: Whether the example is marked as `real` or `teacher`.

The target is approximately 650 valid examples. The dataset is divided into training, validation, and test groups so that the model can be trained and evaluated on separate examples.

The test set must contain at least 50 examples. The examples should follow the format specification and pass the format checks before being used.

## Training plan

The selected base model is `Qwen/Qwen2.5-1.5B-Instruct`.

Training will take place in a free GPU notebook using LoRA fine-tuning. LoRA allows the project to train a relatively small adapter instead of updating every parameter in the original model.

The notebook will:

1. Load the prepared datasets.
2. Load the base language model.
3. Apply the LoRA configuration.
4. Train the adapter.
5. Evaluate checkpoints using validation data.
6. Keep the best checkpoint.
7. Save the trained adapter for local deployment.

The original base model remains separate from the trained adapter.

## Local deployment

After training, FRIDAY will run on the laptop using the base model and the saved LoRA adapter.

The server will expose three main endpoints:

- `/p6/format` — provides the required output format.
- `/p6/answer` — generates a task card from a student's request.
- `/p6/report` — provides the evaluation report and related results.

A verifier key will protect the required project check. Configuration values such as the base model, adapter location, and data-card URL will be supplied through environment variables.

## Evaluation plan

The evaluation will compare three approaches:

1. **Base model with a short prompt:** Measures the model's original ability to follow the format.
2. **Base model with a long prompt:** Measures how much detailed instructions and examples improve formatting.
3. **Tuned model with a short prompt:** Measures whether the LoRA patch has taught the model to follow the format without relying on lengthy instructions.

The evaluation will measure correct task cards, use a 13-word leak check, and calculate a paired interval to assess the difference in performance.

The results will be documented in `EVAL.md`, including the remaining errors and limitations of the evaluation.

## Testing and quality checks

Automated tests will be run throughout development:

```bash
python -m pytest
```

The tests use a fake model so they can run without making real model requests or consuming API credits.

GitHub Actions will also run the tests automatically, with network access disabled.

Before considering the project complete, I will check that:

- The format specification and examples are consistent.
- Dataset examples pass the format checks.
- Training, validation, and test files are generated correctly.
- The best adapter is saved and can be loaded.
- The local server exposes the required endpoints.
- The evaluation script generates `EVAL.md` and `report.json`.
- No API keys or verifier tokens are committed to GitHub.

## Expected outcome

By the end of Project 6, FRIDAY should be able to turn ordinary student requests into consistent three-line task cards using a small fine-tuned language model.

The main objective is not to build a larger model, but to demonstrate how a carefully prepared dataset and a small LoRA patch can improve a model's ability to follow a specific output format.

