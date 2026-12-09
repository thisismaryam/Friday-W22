"""FRIDAY's three Project 6 routes (milestone m5): /p6/format, /p6/answer and /p6/report.

make_app() takes the model as a function, answer_fn(messages, tuned) -> (text, prompt_tokens), so the tests
can pass in a fake one and run with the network off. serve.py passes in the real one from p6/model.py.
"""
import json
import os
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from p6 import fmt
from p6.data import SYSTEM


class AnswerRequest(BaseModel):
    prompt: str
    model: str


def load_report(path="report.json"):
    """The JSON that eval.py wrote. /p6/report serves it as it is."""
    if not os.path.exists(path):
        raise HTTPException(status_code=503, detail="run python eval.py first")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def make_app(answer_fn, key, adapter_url, report_fn=load_report):
    app = FastAPI(title="FRIDAY, Project 6")

    def check_key(authorization):
        # TODO 6 (your Project 1 server, week 8: the test key): the checker sends
        #   "Authorization: Bearer <key>". When authorization is missing, or is not exactly "Bearer " + key,
        #   raise HTTPException(status_code=401, detail="missing or wrong key"). An empty key turns everyone away.
        if not key or authorization != "Bearer " + key:
            raise HTTPException(status_code=401, detail="missing or wrong key")

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.get("/p6/format")
    def p6_format(authorization: Optional[str] = Header(default=None)):
        check_key(authorization)
        return {"name": fmt.NAME, "pattern": fmt.PATTERN, "examples": fmt.EXAMPLES}

    @app.post("/p6/answer")
    def p6_answer(body: AnswerRequest, authorization: Optional[str] = Header(default=None)):
        check_key(authorization)
        # TODO 7 (your Project 1 server, week 8: validation): any model other than "base" or "tuned" gets
        #   raise HTTPException(status_code=400, detail="model must be base or tuned").
        if body.model not in ("base", "tuned"):
            raise HTTPException(status_code=400, detail="model must be base or tuned")
        tuned = body.model == "tuned"
        messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": body.prompt}]
        text, _tokens = answer_fn(messages, tuned)  # the same short system prompt for both models
        return {"answer": text, "model": body.model, "adapter": adapter_url if tuned else None}

    @app.get("/p6/report")
    def p6_report(authorization: Optional[str] = Header(default=None)):
        check_key(authorization)
        return report_fn()

    return app
