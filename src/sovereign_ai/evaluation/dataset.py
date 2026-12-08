import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from sovereign_ai.evaluation.text import normalize

DATA_DIR = Path(__file__).resolve().parents[3] / "evaluation" / "data"

Lang = Literal["en", "ar"]


class Document(BaseModel):
    id: str
    lang: Lang
    title: str
    text: str


class Question(BaseModel):
    id: str
    lang: Lang
    question: str
    answerable: bool
    relevant_doc: str | None = None
    expected_groups: list[list[str]] = Field(default_factory=list)


def _read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_corpus(path: Path | None = None) -> list[Document]:
    return [Document(**row) for row in _read_jsonl(path or DATA_DIR / "corpus.jsonl")]


def load_questions(path: Path | None = None) -> list[Question]:
    return [Question(**row) for row in _read_jsonl(path or DATA_DIR / "questions.jsonl")]


def validate(corpus: list[Document], questions: list[Question]) -> list[str]:
    """Return a list of problems. An empty list means the dataset is consistent."""
    errors: list[str] = []
    doc_ids = [d.id for d in corpus]
    question_ids = [q.id for q in questions]
    if len(doc_ids) != len(set(doc_ids)):
        errors.append("duplicate document ids")
    if len(question_ids) != len(set(question_ids)):
        errors.append("duplicate question ids")

    known = set(doc_ids)
    for q in questions:
        if q.answerable:
            if q.relevant_doc not in known:
                errors.append(f"{q.id}: unknown relevant_doc {q.relevant_doc!r}")
            if not q.expected_groups:
                errors.append(f"{q.id}: answerable question has no expected_groups")
            for group in q.expected_groups:
                if not group or any(not normalize(alt) for alt in group):
                    errors.append(f"{q.id}: empty alternative in expected_groups")
        elif q.relevant_doc is not None or q.expected_groups:
            errors.append(f"{q.id}: unanswerable question must have no relevant_doc or groups")

    for lang in ("en", "ar"):
        if not any(d.lang == lang for d in corpus):
            errors.append(f"no {lang} documents")
        if sum(1 for q in questions if q.lang == lang and not q.answerable) < 3:
            errors.append(f"fewer than 3 unanswerable {lang} questions")
    return errors
