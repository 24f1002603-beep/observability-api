from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

import uuid
import time
from collections import deque


app = FastAPI()
START_TIME = time.time()


REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

logs = deque(maxlen=500)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    REQUEST_COUNTER.inc()
    response = await call_next(request)
    entry = {
    "level": "INFO",
    "ts": time.time(),
    "path": request.url.path,
    "request_id": request_id
}
    logs.append(entry)
    return response
@app.get("/work")
def work(n: int):
    return {
        "email": "24f1002603@ds.study.iitm.ac.in",
        "done": n
    }
@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }
@app.get("/logs/tail")
def tail(limit: int = 10):
    return list(logs)[-limit:]
