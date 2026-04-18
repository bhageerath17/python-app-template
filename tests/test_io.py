"""Test I/O utilities."""

from app.utils.io import clean_for_json


def test_clean_nan():
    import math
    assert clean_for_json(math.nan) is None
    assert clean_for_json(math.inf) is None


def test_clean_nested():
    data = {"a": [1, float("nan"), 3], "b": {"c": float("inf")}}
    result = clean_for_json(data)
    assert result == {"a": [1, None, 3], "b": {"c": None}}


def test_clean_passthrough():
    assert clean_for_json(42) == 42
    assert clean_for_json("hello") == "hello"
    assert clean_for_json([1, 2]) == [1, 2]
