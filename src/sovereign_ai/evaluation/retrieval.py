import math
from collections.abc import Sequence

Vector = Sequence[float]


def cosine(a: Vector, b: Vector) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


def rank_documents(query_vecs: Sequence[Vector], doc_vecs: Sequence[Vector]) -> list[list[int]]:
    """For each query, document indices ordered from most to least similar."""
    rankings = []
    for query in query_vecs:
        scores = [cosine(query, doc) for doc in doc_vecs]
        rankings.append(sorted(range(len(scores)), key=lambda i: -scores[i]))
    return rankings


def rank_of(ranking: Sequence[int], correct_index: int) -> int:
    """1-based position of the correct document."""
    return list(ranking).index(correct_index) + 1


def summarize_ranks(ranks: Sequence[int]) -> dict[str, float]:
    n = len(ranks)
    if n == 0:
        return {"n": 0, "recall_at_1": 0.0, "recall_at_3": 0.0, "mrr": 0.0}
    return {
        "n": n,
        "recall_at_1": sum(r <= 1 for r in ranks) / n,
        "recall_at_3": sum(r <= 3 for r in ranks) / n,
        "mrr": sum(1 / r for r in ranks) / n,
    }
