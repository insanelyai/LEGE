import logging
from typing import Annotated

import psycopg
from fastapi import FastAPI, HTTPException, Query
from pydantic import StringConstraints

from settings import settings as get_settings
from ingestion.embedder import Embedder, EmbedError
from api.services.search import search

log = logging.getLogger("uvicorn.error")

s = get_settings()
embedder = Embedder(s.embed_url, s.embed_model, s.embed_dim)

app = FastAPI()

SearchQuery = Annotated[str, StringConstraints(
    strip_whitespace=True, min_length=1, max_length=500)]


@app.get("/search")
def search_endpoint(q: Annotated[SearchQuery, Query()], limit: Annotated[int, Query(ge=1, le=50)] = 10):
    try:
        with psycopg.connect(s.database_url) as conn:
            results = search(conn, embedder, q, limit)
    except EmbedError as e:
        log.error("search failed embedder unavailable: %s", e)
        raise HTTPException(
            503, "Search is temporarily unavailable. Please try again shortly")
    return {"query": q, "results": results}
