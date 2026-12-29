from __future__ import annotations

import math
from collections.abc import Sequence

from .protocol import Vector


def validate_vector(vector: Sequence[float], expected_dimension: int | None = None) -> Vector:
    values = tuple(float(value) for value in vector)
    if expected_dimension is not None and len(values) != expected_dimension:
        raise ValueError(
            f"vector dimension {len(values)} does not match expected {expected_dimension}"
        )
    if any(not math.isfinite(value) for value in values):
        raise ValueError("vector contains a non-finite value")
    return values


def normalize_vector(vector: Sequence[float], expected_dimension: int | None = None) -> Vector:
    values = validate_vector(vector, expected_dimension)
    norm = math.sqrt(sum(value * value for value in values))
    if norm == 0:
        raise ValueError("cannot normalize a zero vector")
    return tuple(value / norm for value in values)


def cosine_similarity(
    left: Sequence[float],
    right: Sequence[float],
    expected_dimension: int | None = None,
) -> float:
    left_values = validate_vector(left, expected_dimension)
    right_values = validate_vector(right, expected_dimension)
    if len(left_values) != len(right_values):
        raise ValueError("cosine similarity requires equal vector dimensions")
    left_norm = math.sqrt(sum(value * value for value in left_values))
    right_norm = math.sqrt(sum(value * value for value in right_values))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return sum(
        left_value * right_value for left_value, right_value in zip(left_values, right_values)
    ) / (left_norm * right_norm)
