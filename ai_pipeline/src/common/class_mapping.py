"""Canonical class ordering and label mapping across DermaScan AI."""

from __future__ import annotations

from typing import Sequence

CANONICAL_CLASSES: list[str] = ["ACK", "BCC", "MEL", "NEV", "SCC", "SEK"]
CLASS_TO_IDX: dict[str, int] = {code: idx for idx, code in enumerate(CANONICAL_CLASSES)}
IDX_TO_CLASS: dict[int, str] = {idx: code for idx, code in enumerate(CANONICAL_CLASSES)}

HAM_CLASSES: list[str] = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
HAM_TO_IDX: dict[str, int] = {code: idx for idx, code in enumerate(HAM_CLASSES)}

HAM_TO_PAD_EQUIVALENCE: dict[str, str | None] = {
    "akiec": "ACK",
    "bcc": "BCC",
    "bkl": "SEK",
    "df": None,
    "mel": "MEL",
    "nv": "NEV",
    "vasc": None,
}


def assert_class_order(classes: Sequence[str], expected: Sequence[str] = CANONICAL_CLASSES) -> None:
    """Assert that class list matches the expected canonical alphabetical order."""
    actual = list(classes)
    exp = list(expected)
    if actual != exp:
        raise AssertionError(f"Class order mismatch: actual={actual} != expected={exp}")
