"""FRIDAY's three /p6 routes (milestone m5), with a fake model in place of the real one, so this runs in the
tests workflow with the network off."""
from fastapi.testclient import TestClient

from p6.server import make_app

KEY = "test-key-123"
CARD = "TASK: Swim class\nWHEN: Wednesday\nMINUTES: 45"
REPORT = {"base_model": "Qwen/Qwen2.5-1.5B-Instruct", "test_cards": 50}


def fake_model(messages, tuned):
    assert messages[0]["role"] == "system" and messages[-1]["role"] == "user"
    return (CARD if tuned else "Sure! Swim on Wednesday."), 12


client = TestClient(make_app(fake_model, KEY, "https://huggingface.co/you/patch", report_fn=lambda: REPORT))
OK = {"Authorization": "Bearer " + KEY}


def test_format_route():
    r = client.get("/p6/format", headers=OK)
    assert r.status_code == 200 and set(r.json()) == {"name", "pattern", "examples"}, r.text


def test_both_models_answer():
    tuned = client.post("/p6/answer", headers=OK, json={"prompt": "Swim?", "model": "tuned"}).json()
    base = client.post("/p6/answer", headers=OK, json={"prompt": "Swim?", "model": "base"}).json()
    assert tuned == {"answer": CARD, "model": "tuned", "adapter": "https://huggingface.co/you/patch"}, tuned
    assert base["model"] == "base" and base["adapter"] is None, base


def test_a_missing_or_wrong_key_gets_401():
    for headers in ({}, {"Authorization": "Bearer made-up"}, {"Authorization": KEY}):
        for r in (client.get("/p6/format", headers=headers), client.get("/p6/report", headers=headers),
                  client.post("/p6/answer", headers=headers, json={"prompt": "x", "model": "tuned"})):
            assert r.status_code == 401, f"TODO 6 in p6/server.py: {r.request.method} {r.request.url.path} with {headers or 'no key'} should get 401, got {r.status_code}."


def test_any_other_model_gets_400():
    r = client.post("/p6/answer", headers=OK, json={"prompt": "x", "model": "huge"})
    assert r.status_code == 400, f"TODO 7 in p6/server.py: model 'huge' should get 400, got {r.status_code}."


def test_report_route():
    assert client.get("/p6/report", headers=OK).json() == REPORT
