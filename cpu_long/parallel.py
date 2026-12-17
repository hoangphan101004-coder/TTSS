from collections.abc import Iterator

from src.errors import InputError


def iter_chunks(
    candidates: list[bytes],
    chunk_size: int,
) -> Iterator[tuple[int, list[bytes]]]:
    """Lần lượt trả vị trí bắt đầu và nội dung mỗi đoạn."""
    if type(chunk_size) is not int or chunk_size <= 0:
        raise InputError(
            "ARGUMENT_INVALID",
            "chunk_size must be a positive integer",
        )

    for base_index in range(0, len(candidates), chunk_size):
        chunk = candidates[base_index:base_index + chunk_size]
        yield base_index, chunk
from concurrent.futures import ProcessPoolExecutor, as_completed

from .serial import search_serial_full


def search_chunk_full(
    chunk: list[bytes],
    target: bytes,
) -> tuple[int | None, int]:
    """Worker trả chỉ số cục bộ và số ứng viên đã băm."""
    return search_serial_full(chunk, target)


def search_process_full(
    candidates: list[bytes],
    target: bytes,
    workers: int,
    chunk_size: int,
) -> tuple[int | None, int]:
    """Quét hết bằng nhiều tiến trình; dữ liệu phải hợp lệ trước."""
    if type(workers) is not int or not 1 <= workers <= 61:
        raise InputError(
            "ARGUMENT_INVALID",
            "workers must be an integer from 1 to 61 on Windows",
        )

    if type(chunk_size) is not int or chunk_size <= 0:
        raise InputError(
            "ARGUMENT_INVALID",
            "chunk_size must be a positive integer",
        )

    if not candidates:
        return None, 0

    first_index = None
    processed_count = 0

    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(search_chunk_full, chunk, target): base_index
            for base_index, chunk in iter_chunks(candidates, chunk_size)
        }

        for future in as_completed(futures):
            base_index = futures[future]
            local_index, count = future.result()
            processed_count += count

            if local_index is not None:
                global_index = base_index + local_index

                if first_index is None or global_index < first_index:
                    first_index = global_index

    return first_index, processed_count
def search_process_early(
    candidates: list[bytes],
    target: bytes,
    workers: int,
    chunk_size: int,
    batch_size: int,
) -> tuple[int | None, int]:
    """Dừng theo lô; dữ liệu phải được kiểm tra trước."""
    if type(workers) is not int or not 1 <= workers <= 61:
        raise InputError(
            "ARGUMENT_INVALID",
            "workers must be an integer from 1 to 61 on Windows",
        )

    for name, value in (
        ("chunk_size", chunk_size),
        ("batch_size", batch_size),
    ):
        if type(value) is not int or value <= 0:
            raise InputError(
                "ARGUMENT_INVALID",
                f"{name} must be a positive integer",
            )

    if not candidates:
        return None, 0

    processed_count = 0

    with ProcessPoolExecutor(max_workers=workers) as executor:
        for batch_start, batch in iter_chunks(candidates, batch_size):
            first_index = None

            futures = {
                executor.submit(search_chunk_full, chunk, target):
                    batch_start + chunk_start
                for chunk_start, chunk in iter_chunks(batch, chunk_size)
            }

            for future in as_completed(futures):
                chunk_base = futures[future]
                local_index, count = future.result()
                processed_count += count

                if local_index is not None:
                    global_index = chunk_base + local_index

                    if first_index is None or global_index < first_index:
                        first_index = global_index

            # Đã thu kết quả của mọi tác vụ trong lô hiện tại.
            if first_index is not None:
                return first_index, processed_count

    return None, processed_count


