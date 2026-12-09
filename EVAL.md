# Base vs prompted vs tuned

72 locked test cards, 561 training cards.

| arm | passes | prompt tokens (average) |
|---|---|---|
| base | 0 of 72 | 45.0 |
| prompted | 58 of 72 | 115.0 |
| tuned | 71 of 72 | 45.0 |

Tuned minus prompted: +0.181, 95% paired interval +0.097 to +0.278 (1000 rounds, seed 22).
Leaked test cards (13-word overlap): 0. Too short to check: 0.



## What the evaluation tells us

At first, the base model struggled with the task. Even with a short prompt, it couldn't produce a single card in the correct format.

The next attempt gave the model a much longer prompt, including detailed rules and examples. That helped a lot: it produced 58 correct cards out of 72.

But the most interesting result came from the tuned patch. Instead of relying on a long list of instructions, the patched model used the short prompt and still produced 71 correct cards out of 72.

In other words, the tuned patch came very close to getting every card right. The interval was also above zero, suggesting that the improvement was unlikely to be due to random variation.

## The one mistake that remained

There was just one card the tuned patch didn't get quite right.

The request asked the model to "include a minutes estimate". The model copied that wording into its output and wrote:

`MINUTES ESTIMATE: 20`

The required format was:

`MINUTES: 20`

It understood that a time estimate was needed, but it reused the wording from the request instead of following the exact label required by the format.

## What this evaluation cannot prove

These results are encouraging, but they don't mean the model will handle every real-world request perfectly.

All the test cards were generated from the same 28 tasks and 25 sentence templates. That means the evaluation examples were relatively similar to one another and may have been easier than unfamiliar requests from real users.

There is another limitation: the leak check can detect copied text, but it cannot reliably detect copied structure. A model might reproduce the same underlying pattern without copying the exact words, and this check could miss it.

**The takeaway:** The tuned patch performed much better on this evaluation, but it still needs testing on more varied, unfamiliar examples before we can confidently say how well it will perform in real use.

