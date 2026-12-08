import pytest

from sovereign_ai.evaluation.retrieval import cosine, rank_documents, rank_of, summarize_ranks


def test_ranking_orders_by_similarity():
    docs = [[1.0, 0.0], [0.0, 1.0]]
    assert rank_documents([[0.9, 0.1]], docs) == [[0, 1]]
    assert rank_documents([[0.1, 0.9]], docs) == [[1, 0]]


def test_vector_length_does_not_matter():
    docs = [[1.0, 0.0], [0.0, 1.0]]
    assert rank_documents([[10.0, 1.0]], docs) == rank_documents([[0.1, 0.01]], docs)
    assert cosine([2.0, 0.0], [5.0, 0.0]) == pytest.approx(1.0)


def test_rank_of_is_one_based():
    assert rank_of([2, 0, 1], 2) == 1
    assert rank_of([2, 0, 1], 1) == 3


def test_summary_metrics():
    summary = summarize_ranks([1, 2, 4])
    assert summary["recall_at_1"] == pytest.approx(1 / 3)
    assert summary["recall_at_3"] == pytest.approx(2 / 3)
    assert summary["mrr"] == pytest.approx((1 + 0.5 + 0.25) / 3)
