"""Profiling arithmetic shared by runtime and later benchmark code."""


def elapsed_ms(start_ns: int, end_ns: int) -> float:
    if end_ns < start_ns:
        raise ValueError('Profiling END precedes START')
    return (end_ns - start_ns) / 1_000_000
