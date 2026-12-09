# DATA_CARD — FRIDAY Format Patch

## Data source

The dataset contains 700 synthetic examples written by an AI coding assistant. They are not real conversations or messages from actual users. The examples cover 28 school-related tasks and use 25 sentence templates.

## Data cleaning

No examples failed the format check, and no duplicate examples were found. Therefore, zero examples were removed for formatting failures or duplication.

## Dataset split

The 700 examples were split using a hash of each question:

- Training: 561 examples
- Validation: 67 examples
- Testing: 72 examples

## Observations from the examples

After reading the first 50 lines of `chats.jsonl`, I noticed that the questions follow a repeated template pattern. The first group of examples asks for the same task, reviewing algebra flashcards on Monday evening, but phrases the request in different ways. The next group repeats this pattern for finishing biology lab notes on Tuesday after class. Although the wording of the questions changes, the expected three-line answer stays exactly the same for each task, including the estimated minutes. This shows that the dataset varies the wording more than the underlying task or expected answer.

## Limitations

The dataset is narrow and focuses on school-related tasks. It contains synthetic examples rather than real user conversations. The test cards are similar in style and structure to the training cards, so a high evaluation score may be easier to achieve than it would be on unfamiliar, real-world requests. The results may not reflect how well the patch handles broader or more unpredictable requests.
