from sovereign_ai.evaluation.text import answer_matches, normalize


def test_arabic_indic_digits_become_ascii():
    assert normalize("٢٥") == "25"


def test_thousands_separator_is_removed():
    assert normalize("2,000 AED") == "2000 aed"


def test_diacritics_and_letter_variants_are_unified():
    assert normalize("أَرْبَعَة") == normalize("اربعه")


def test_digits_match_whole_tokens_only():
    assert answer_matches("The limit is 25 days", [["25"]])
    assert not answer_matches("The limit is 25 days", [["5"]])


def test_every_group_must_match():
    groups = [["no"], ["hr", "human resources"]]
    assert not answer_matches("No.", groups)
    assert answer_matches("No, you need approval from HR.", groups)


def test_multi_word_alternative_matches_as_phrase():
    assert answer_matches("بعد موافقة الموارد البشرية", [["الموارد البشرية"]])


def test_cross_script_digits_and_empty_groups():
    assert answer_matches("يجب التبليغ خلال ٢٤ ساعة", [["24"]])
    assert not answer_matches("anything at all", [])
