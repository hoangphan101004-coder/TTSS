import hashlib


def search_serial_full(
    candidates: list[bytes],
    target: bytes,
) -> tuple[int | None, int]:
    """Quét hết danh sách ứng viên đã được kiểm tra hợp lệ."""
    first_index = None
    processed_count = 0

    for index, candidate in enumerate(candidates):
        candidate_hash = hashlib.sha256(candidate).digest()
        processed_count += 1

        if candidate_hash == target and first_index is None:
            first_index = index

    return first_index, processed_count