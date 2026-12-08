"""Compare an embedding model on the synthetic bilingual retrieval set.

Usage:
    uv run --group models python -m sovereign_ai.evaluation.embedding_eval --model <name>
"""

import argparse
import json
import resource
import time
from pathlib import Path

from sovereign_ai.evaluation.dataset import DATA_DIR, load_corpus, load_questions
from sovereign_ai.evaluation.retrieval import rank_documents, rank_of, summarize_ranks

CACHE_DIR = Path.home() / ".cache" / "sovereignai" / "models"
RESULTS_DIR = DATA_DIR.parent / "results"
MIN_RECALL_AT_3 = 0.90  # frozen in evaluation/README.md


def peak_memory_mib() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # KiB on Linux


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--query-prefix", default="")
    parser.add_argument("--doc-prefix", default="")
    parser.add_argument("--tag", default="", help="suffix for the results file name")
    args = parser.parse_args()

    from fastembed import TextEmbedding  # only the "models" dependency group has it

    corpus = load_corpus()
    questions = [q for q in load_questions() if q.answerable]
    doc_index = {d.id: i for i, d in enumerate(corpus)}

    start = time.perf_counter()
    model = TextEmbedding(model_name=args.model, cache_dir=str(CACHE_DIR))
    load_seconds = time.perf_counter() - start

    doc_texts = [args.doc_prefix + d.text for d in corpus]
    query_texts = [args.query_prefix + q.question for q in questions]
    start = time.perf_counter()
    doc_vecs = [v.tolist() for v in model.embed(doc_texts)]
    query_vecs = [v.tolist() for v in model.embed(query_texts)]
    embed_seconds = time.perf_counter() - start

    rankings = rank_documents(query_vecs, doc_vecs)
    all_ranks, same, cross, missed = [], [], [], []
    per_question = {}
    for question, ranking in zip(questions, rankings, strict=True):
        correct = doc_index[question.relevant_doc]
        rank = rank_of(ranking, correct)
        all_ranks.append(rank)
        per_question[question.id] = rank
        (same if question.lang == corpus[correct].lang else cross).append(rank)
        if rank > 3:
            missed.append(question.id)

    texts = len(doc_texts) + len(query_texts)
    result = {
        "model": args.model,
        "dimension": len(doc_vecs[0]),
        "query_prefix": args.query_prefix,
        "doc_prefix": args.doc_prefix,
        "load_seconds": round(load_seconds, 2),
        "embed_seconds": round(embed_seconds, 2),
        "ms_per_text": round(1000 * embed_seconds / texts, 1),
        "peak_memory_mib": round(peak_memory_mib()),
        "overall": summarize_ranks(all_ranks),
        "same_language": summarize_ranks(same),
        "cross_lingual": summarize_ranks(cross),
        "missed_top3": missed,
        "ranks": per_question,
    }
    result["passes_threshold"] = (
        result["same_language"]["recall_at_3"] >= MIN_RECALL_AT_3
        and result["cross_lingual"]["recall_at_3"] >= MIN_RECALL_AT_3
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    suffix = f"-{args.tag}" if args.tag else ""
    out = RESULTS_DIR / f"embeddings-{args.model.replace('/', '__')}{suffix}.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"\nwritten: {out}")


if __name__ == "__main__":
    main()
