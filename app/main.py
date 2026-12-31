import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine, text

app = FastAPI()


@app.get("/health")
def health():
    database_url = os.getenv("DATABASE_URL", "")
    if not database_url:
        return JSONResponse(
            status_code=503, content={"status": "error", "database": "unreachable"}
        )
    try:
        engine = create_engine(database_url, connect_args={"connect_timeout": 3})
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        engine.dispose()
        return {"status": "ok", "database": "ok"}
    except Exception:
        return JSONResponse(
            status_code=503, content={"status": "error", "database": "unreachable"}
        )
