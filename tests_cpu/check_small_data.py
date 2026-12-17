import hashlib

from src.data import load_candidates
from src.reference import find_first_reference

candidates = load_candidates("tests_cpu/data/small.jsonl")
assert len(candidates) == 7, "Bo du lieu mau phai co dung 7 ung vien"

cases = [
    ("dau", b"cat", 0),
    ("trung", b"abc", 1),
    ("cuoi", b"\x00", 6),
    ("khong_co", b"not-in-dictionary", None),
]

for name, value, expected in cases:
    target = hashlib.sha256(value).digest()
    actual = find_first_reference(candidates, target)

    print(name, "| expected:", expected, "| actual:", actual)
    assert actual == expected, f"Sai ket qua o ca {name}"

print("Tat ca 4 ca doi chieu deu dat")