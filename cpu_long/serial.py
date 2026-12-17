import hashlib
from src.errors import InputError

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
def search_serial_early(
    candidates: list[bytes],
    target: bytes,
    batch_size: int,
) -> tuple[int | None, int]:
    """Dừng sau lô đầu tiên có kết quả; đầu vào đã được kiểm tra."""
    if type(batch_size) is not int or batch_size <= 0:
        raise InputError(
            "ARGUMENT_INVALID",
            "batch_size must be a positive integer",
        )

    processed_count = 0

    for batch_start in range(0, len(candidates), batch_size):
        batch = candidates[batch_start:batch_start + batch_size]

        local_index, count = search_serial_full(batch, target)
        processed_count += count

        if local_index is not None:
            global_index = batch_start + local_index
            return global_index, processed_count

    return None, processed_count