from fastapi import FastAPI, Request, Header, HTTPException, Query
from fastapi.responses import JSONResponse
import os
import sqlite3

from app.models import init_db, get_db_path
from app.schemas import WebhookMessage
from app.storage import insert_message, list_messages, get_stats
from app.security import is_valid_signature
from app.logging_utils import log_request


app = FastAPI()
app.middleware("http")(log_request)



# ---------- STARTUP ----------
@app.on_event("startup")
def startup():
    init_db()


# ---------- HEALTH CHECKS ----------
@app.get("/health/live")
def health_live():
    return {"status": "alive"}


@app.get("/health/ready")
def health_ready():
    # Check WEBHOOK_SECRET
    if not os.getenv("WEBHOOK_SECRET"):
        return JSONResponse(status_code=503, content={"status": "not ready"})

    # Check DB connectivity
    try:
        conn = sqlite3.connect(get_db_path())
        conn.execute("SELECT 1")
        conn.close()
    except Exception:
        return JSONResponse(status_code=503, content={"status": "not ready"})

    return {"status": "ready"}


# ---------- WEBHOOK (NO HMAC YET) ----------
@app.post("/webhook")
async def webhook(
    request: Request,
    payload: WebhookMessage,
    x_signature: str | None = Header(default=None, alias="X-Signature"),
):
    raw_body = await request.body()

    if not is_valid_signature(raw_body, x_signature):
        # 401 with exact response shape
        raise HTTPException(status_code=401, detail="invalid signature")

    insert_message(payload)
    return {"status": "ok"}

@app.get("/messages")
def get_messages(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    from_: str | None = Query(None, alias="from"),
    since: str | None = None,
    q: str | None = None,
):
    data, total = list_messages(
        limit=limit,
        offset=offset,
        from_msisdn=from_,
        since=since,
        q=q,
    )

    return {
        "data": data,
        "total": total,
        "limit": limit,
        "offset": offset,
    }
@app.get("/stats")
def stats():
    return get_stats()
