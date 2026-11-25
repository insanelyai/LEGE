import httpx
import math


class EmbedError(RuntimeError):
    pass


class Embedder:
    def __init__(
            self,
            url: str,
            model: str,
            dim: int,
            *,
            batch: int = 16,
            client: httpx.Client | None = None
    ):
        self.url, self.model, self.dim, self.batch = url, model, dim, batch
        self.client = client or httpx.Client(timeout=120)

    def embed(self, texts: list[str]) -> list[list[float]]:
        out: list[list[float]] = []
        for i in range(0, len(texts), self.batch):
            parts = texts[i: i + self.batch]
            try:
                r = self.client.post(
                    f'{self.url}/embeddings', json={"model": self.model, "input": parts})
                r.raise_for_status()
            except httpx.HTTPError as e:
                raise EmbedError(
                    f"embedding request to {self.url} failed ({e}). Is the embedder running? For ollama:"
                    f"`ollama serve` and `ollama pull` {self.model}"
                ) from None
            data = sorted(r.json()["data"], key=lambda d: d["index"])
            if (len(data) != len(parts)):
                raise EmbedError(
                    f"asked for {len(parts)} embeddings, got {len(data)}"
                )
            for d in data:
                if len(d["embedding"]) != self.dim:
                    raise EmbedError(
                        f"{self.model} returned {len(d["embedding"])} dimensions, expected {self.dim}"
                    )
                out.append(normalise(d["embedding"]))
        return out


def normalise(v: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in v))
    if norm == 0:
        raise EmbedError(
            "the embedder returned a zero vector"
        )
    return [x/norm for x in v]


def to_pg(v: list[float]) -> str:
    return "[" + ",".join(repr(x) for x in v) + "]"


def from_pg(text: str) -> list[float]:
    return [float(x) for x in text.strip("[]").split(",")]
