from sovereign_ai.evaluation.dataset import Question, load_corpus, load_questions, validate


def test_dataset_is_valid():
    assert validate(load_corpus(), load_questions()) == []


def test_dataset_counts():
    corpus, questions = load_corpus(), load_questions()
    assert len(corpus) == 12
    assert sum(1 for q in questions if q.answerable) == 24
    assert sum(1 for q in questions if not q.answerable) == 6
    assert {d.lang for d in corpus} == {"en", "ar"}


def test_cross_lingual_balance():
    docs = {d.id: d.lang for d in load_corpus()}
    answerable = [q for q in load_questions() if q.answerable]
    cross = [q for q in answerable if q.lang != docs[q.relevant_doc]]
    assert len(cross) == 12
    assert len(answerable) - len(cross) == 12


def test_validator_catches_unknown_document():
    bad = [
        Question(
            id="X1",
            lang="en",
            question="q",
            answerable=True,
            relevant_doc="NOPE",
            expected_groups=[["a"]],
        )
    ]
    errors = validate(load_corpus(), bad)
    assert any("unknown relevant_doc" in e for e in errors)
