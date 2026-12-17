"""Модульні тести інструмента ADK-агента без звернень до API."""

from app.environment import NOT_FOUND, lookup_test_technique


def test_lookup_existing_technique() -> None:
    assert lookup_test_technique("BVA").startswith("boundary-value-analysis:")


def test_lookup_missing_technique() -> None:
    assert lookup_test_technique("classification tree").startswith(NOT_FOUND)
