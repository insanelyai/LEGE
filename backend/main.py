import logging
from contextlib import asynccontextmanager
from typing import Annotated

import psycopg
from fastapi import FastAPI, HTTPException, Query
from psycopg_pool import ConnectionPool
from pydantic import StringConstraints

from settings import settings as get_settings
from ingestion.embedder import Embedder, EmbedError
from api.services.search import search

log = logging.getLogger("uvicorn.error")

s = get_settings()
embedder = Embedder(s.embed_url, s.embed_model, s.embed_dim)

pool = ConnectionPool(
    s.database_url,
    min_size=1,
    max_size=10,
    timeout=5,
    check=ConnectionPool.check_connection,
    open=False,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    yield
    pool.close()


app = FastAPI(lifespan=lifespan)

SearchQuery = Annotated[str, StringConstraints(
    strip_whitespace=True, min_length=1, max_length=500)]

UNAVAILABLE = "Search is temporarily unavailable. Please try again shortly"


@app.get("/search")
def search_endpoint(q: Annotated[SearchQuery, Query()], limit: Annotated[int, Query(ge=1, le=50)] = 10):
    try:
        with pool.connection() as conn:
            results = search(conn, embedder, q, limit)
    except EmbedError as e:
        log.error("search failed, embedder unavailable: %s", e)
        raise HTTPException(503, UNAVAILABLE)
    except psycopg.OperationalError as e:
        log.error("search failed, database unavailable: %s", e)
        raise HTTPException(503, UNAVAILABLE)
    return {"query": q, "results": results}
