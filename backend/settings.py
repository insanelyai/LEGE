
import os
from pathlib import Path
from dataclasses import dataclass


REPO = Path(__file__).resolve().parents[1]
# print("[TARGETED FILE PATH]", REPO)


@dataclass(frozen=True)
class Settings:
    database_url: str
    embed_url: str
    embed_model: str
    embed_dim: int
    processed_dir: Path


def settings() -> Settings:
    env = os.environ.get
    return Settings(
        database_url=env(
            "DATABASE_URL", "postgres://legalease:legalease@localhost:5432/legalease"),
        embed_url=env("EMBED_URL", "http://localhost:11434/v1"),
        embed_model=env("EMBED_MODEL", "bge-m3"),
        embed_dim=int(env("EMBED_DIM", "1024")),
        processed_dir=Path(
            env("PROCESSED_DIR", str(REPO/"ingestion/processed")))
    )
