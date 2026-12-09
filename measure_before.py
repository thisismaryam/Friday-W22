"""Measure the base model with the short and best prompts on validation cards only."""
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from eval import BEST_PROMPT
from p6.data import SYSTEM, read_jsonl
from p6.fmt import matches

BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_NEW_TOKENS = 60
CARD_COUNT = 30


def main():
    rows = read_jsonl("data/val.jsonl")[:CARD_COUNT]
    if len(rows) < CARD_COUNT:
        raise ValueError(f"need {CARD_COUNT} validation cards; found {len(rows)}")

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, dtype=torch.float32)
    model.eval()

    for label, system in (("short", SYSTEM), ("best", BEST_PROMPT)):
        passes = 0
        seconds = 0.0
        for row in rows:
            question = row["messages"][-2]["content"]
            messages = [{"role": "system", "content": system},
                        {"role": "user", "content": question}]
            start = time.perf_counter()
            encoded = tokenizer.apply_chat_template(
                messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
            )
            with torch.inference_mode():
                output = model.generate(**encoded, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
            seconds += time.perf_counter() - start
            prompt_tokens = encoded["input_ids"].shape[-1]
            answer = tokenizer.decode(output[0][prompt_tokens:], skip_special_tokens=True).strip()
            passes += int(matches(answer))

        print(f"{label}: {passes}/{CARD_COUNT} passes; {seconds / CARD_COUNT:.2f} seconds per answer")


if __name__ == "__main__":
    main()
