import json
import time
import uuid
from datetime import datetime
from fastapi import Request


async def log_request(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.time()

    response = await call_next(request)

    latency_ms = int((time.time() - start) * 1000)

    log = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "level": "INFO",
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "latency_ms": latency_ms,
    }

    print(json.dumps(log))
    return response
