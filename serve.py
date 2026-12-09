"""Start FRIDAY's Project 6 server on your laptop, with the real model:

    python -m pip install -r requirements.txt -r requirements-model.txt
    export CONVERGE_VERIFIER_TOKEN=...     (the test key from the project page; on Windows: set ...)
    python serve.py

Then, in a second terminal, expose it while the check runs: cloudflared tunnel --url http://localhost:8000
Keep the laptop awake and plugged in, and answer one request at a time (uvicorn here runs one worker).
"""
import os

import uvicorn

from p6 import model
from p6.server import make_app

app = make_app(model.load(), key=os.environ.get("CONVERGE_VERIFIER_TOKEN", ""), adapter_url=model.ADAPTER_URL)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, workers=1)
