import os

from fastapi import FastAPI, HTTPException
from redis import Redis
from sqlalchemy import text

from credit_risk.api.routes import router
from credit_risk.database.connection import engine

app = FastAPI(
    title="Enterprise Credit Risk Analytics API",
    version="2.0.0",
    description="Credit Risk and Loan Portfolio Management API",
)

app.include_router(router)

redis_client = Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
    socket_connect_timeout=3,
)


@app.get("/")
def root():
    return {
        "project": "Enterprise Credit Risk Analytics",
        "version": "2.0.0",
        "status": "running",
    }


@app.get("/health")
def health():
    checks = {}

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        checks["postgresql"] = "connected"
    except Exception:
        checks["postgresql"] = "unavailable"

    try:
        redis_client.ping()
        checks["redis"] = "connected"
    except Exception:
        checks["redis"] = "unavailable"

    healthy = all(
        value == "connected" for value in checks.values()
    )

    result = {
        "status": "ok" if healthy else "unhealthy",
        "checks": checks,
    }

    if not healthy:
        raise HTTPException(status_code=503, detail=result)

    return result


@app.post("/visits")
def visits():
    try:
        count = redis_client.incr("visits")
        return {"visits": count}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Redis unavailable",
        )
