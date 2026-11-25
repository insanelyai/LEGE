import sys

import psycopg
from psycopg.rows import dict_row

from settings import settings as get_settings
from ingestion.embedder import Embedder, to_pg

POOL = 50
K = 60

HYBRID_SQL = """
WITH vec AS (
    SELECT id, row_number() OVER (ORDER BY embedding <=> %(v)s::vector) AS r
    FROM chunks
    ORDER BY embedding <=> %(v)s::vector
    LIMIT %(pool)s
),
kw AS (
    SELECT id, row_number() OVER (ORDER BY ts_rank_cd(tsv, query) DESC) AS r
    FROM chunks, websearch_to_tsquery('english', %(q)s) query
    WHERE tsv @@ query
    ORDER BY ts_rank_cd(tsv, query) DESC
    LIMIT %(pool)s
)
SELECT c.id, c.doc, c.citation, c.breadcrumb, c.body, c.pages,
    vec.r AS vec_rank,
    kw.r AS kw_rank,
    (COALESCE(1.0/(%(k)s + vec.r), 0) + COALESCE(1.0/(%(k)s + kw.r), 0))::float AS score
FROM vec FULL JOIN kw USING (id)
JOIN chunks c USING (id)
ORDER BY score DESC
LIMIT %(limit)s
"""


def search(conn: psycopg.Connection, embedder: Embedder, q: str, limit: int = 10) -> list[dict]:
    [v] = embedder.embed([q])
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(HYBRID_SQL, {"q": q, "v": to_pg(
            v), "pool": POOL, "k": K, "limit": limit})
        return cur.fetchall()


if __name__ == "__main__":
    s = get_settings()
    embedder = Embedder(s.embed_url, s.embed_model, s.embed_dim)
    with psycopg.connect(s.database_url) as conn:
        for r in search(conn, embedder, " ".join(sys.argv[1:])):
            print(
                f"{r['score']:.4f} {r['citation']:<16} vec={r['vec_rank']} kw={r['kw_rank']}")
