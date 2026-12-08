import re
import unicodedata

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})
_DIACRITICS = re.compile("[\u064b-\u065f\u0670\u0640]")
_THOUSANDS = re.compile(r"(?<=\d)[,\u066c](?=\d{3})")
_PUNCTUATION = re.compile(r"[^\w\s]")


def normalize(text: str) -> str:
    """Lowercase, unify Arabic digits and letter variants, drop diacritics and punctuation."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.translate(_DIGITS)
    text = _THOUSANDS.sub("", text)
    text = _DIACRITICS.sub("", text)
    text = text.translate(_LETTERS)
    text = _PUNCTUATION.sub(" ", text)
    return " ".join(text.split())


def _matches(normalized_answer: str, tokens: set[str], alternative: str) -> bool:
    alt = normalize(alternative)
    if not alt:
        return False
    if " " in alt:
        return f" {alt} " in f" {normalized_answer} "
    return alt in tokens  # whole-token match, so "5" does not match inside "25"


def answer_matches(answer: str, groups: list[list[str]]) -> bool:
    """True if every group has at least one alternative present in the answer."""
    if not groups:
        return False
    normalized = normalize(answer)
    tokens = set(normalized.split())
    return all(any(_matches(normalized, tokens, alt) for alt in group) for group in groups)
