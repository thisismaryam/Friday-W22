# data/

`python -m p6.data chats.jsonl` writes three files here, one chat per line (system, user, assistant):

- `train.jsonl`: about 80% of the cards. Training learns from these.
- `val.jsonl`: about 10%. They pick the best copy during training.
- `test.jsonl`: about 10%, the locked drawer. Nobody trains on them, tunes on them, or peeks.

Project 6 needs at least 200 training and 50 test cards. `tests/test_data.py` checks them once they are here.

How many to make: the hash puts about 1 card in 10 in `test.jsonl`, and which ones is luck. 500 cards that pass your
check give 50 test cards only about half the time; about 650 give 50 or more about 98 times in 100. Short? Add more
requests and run `python -m p6.data chats.jsonl` again: the hash keeps every old card in the pile it was in.
