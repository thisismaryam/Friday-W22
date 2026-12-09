"""The base model plus your patch, on your laptop's processor (s6-w22-d3, "Base and tuned, from one model in
memory"). One copy of the base sits in memory; the patch is switched off for base answers.

This file needs the model libraries: python -m pip install -r requirements-model.txt
The tests never import it (they use a fake model), so the tests workflow stays fast and offline.
"""
import os
import re
import threading
import time

# Fill these in once your patch is on the Hub (milestone m4). The base model name must be exactly the one on
# its Hub page, the one your model card's base_model: line names, and the one /p6/report reports.
# The course's pick (s6-w22-d3, "Which base model to train"): Qwen2.5 1.5B Instruct, licence apache-2.0, no login
# gate, not a thinking model. Train on another? Set P6_BASE_MODEL and P6_LICENSE to its name and licence id.
BASE_MODEL = os.environ.get("P6_BASE_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
LICENSE = os.environ.get("P6_LICENSE", "apache-2.0")  # the base model's licence id: the same as your card's license:
ADAPTER = os.environ.get("P6_ADAPTER", "your-name/friday-card-patch")
ADAPTER_URL = "https://huggingface.co/" + ADAPTER

MAX_NEW_TOKENS = 60  # a card is short; a low limit keeps every answer inside the 30 seconds

# A safety net: a thinking model (Qwen3, for one) starts its answer with a <think>...</think> block, even an empty
# one, and re.fullmatch then refuses every card. Train on a model that doesn't think; this only catches a slip.
THINK = re.compile(r"\A\s*<think>.*?</think>\s*", re.DOTALL)


def strip_think(text):
    """The answer without one leading <think>...</think> block, if it has one."""
    return THINK.sub("", text, count=1).strip()


def load(base_model=BASE_MODEL, adapter=ADAPTER):
    """-> answer(messages, tuned) -> (text, prompt_tokens). Slow the first time: it downloads the base."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(adapter)  # the tokenizer you pushed with the patch: same chat template
    # 32 bits on the processor: newer Transformers would pick the model's own 16 bits, which can run much more
    # slowly on a laptop processor. A 1.5B base then takes about 6 GB of memory.
    base = AutoModelForCausalLM.from_pretrained(base_model, dtype=torch.float32)
    model = PeftModel.from_pretrained(base, adapter)
    model.eval()
    one_at_a_time = threading.Lock()  # requests queue here instead of sharing the processor

    def answer(messages, tuned):
        with one_at_a_time:
            return _answer(messages, tuned)

    def _answer(messages, tuned):
        enc = tok.apply_chat_template(messages, add_generation_prompt=True,
                                      return_tensors="pt", return_dict=True)
        start = time.perf_counter()
        if tuned:
            out = model.generate(**enc, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
        else:
            with model.disable_adapter():  # patch off: the base model
                out = model.generate(**enc, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
        prompt_tokens = enc["input_ids"].shape[-1]
        text = strip_think(tok.decode(out[0][prompt_tokens:], skip_special_tokens=True))
        print(f"{'tuned' if tuned else 'base'}: {time.perf_counter() - start:.1f} s, {prompt_tokens} prompt tokens")
        return text, prompt_tokens

    return answer
