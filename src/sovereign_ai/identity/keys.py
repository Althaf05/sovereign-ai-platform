import hashlib
import secrets

KEY_PREFIX = "sk-sov-"


def generate_api_key() -> str:
    """Return a new random API key. It is shown once and never stored."""
    return KEY_PREFIX + secrets.token_urlsafe(32)


def hash_api_key(key: str) -> str:
    """SHA-256 is adequate here because keys are long and random, not human passwords."""
    return hashlib.sha256(key.encode()).hexdigest()
