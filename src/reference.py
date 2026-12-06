"""Small sequential hashlib oracle for tests, not a CPU benchmark program."""
import hashlib
from collections.abc import Sequence

from .errors import InputError
from .models import validate_candidate


def sha256_reference(candidate: bytes) -> bytes:
    validate_candidate(candidate)
    return hashlib.sha256(candidate).digest()


def find_first_reference(candidates: Sequence[bytes], target: bytes) -> int | None:
    if not isinstance(target, bytes) or len(target) != 32:
        raise InputError('TARGET_INVALID', 'Target digest must be exactly 32 bytes')
    # Validate all input, including candidates after a potential early match.
    for candidate in candidates:
        validate_candidate(candidate)
    return next((i for i, c in enumerate(candidates)
                 if hashlib.sha256(c).digest() == target), None)
