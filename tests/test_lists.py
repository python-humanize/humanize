from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pytest

import humanize


@pytest.mark.parametrize(
    "test_args, expected",
    [
        ([["1", "2", "3"]], "1, 2 and 3"),
        ([["one", "two", "three"]], "one, two and three"),
        ([["one", "two"]], "one and two"),
        ([["one"]], "one"),
        ([[]], ""),
        ([[""]], ""),
        ([[1, 2, 3]], "1, 2 and 3"),
        ([[1, "two"]], "1 and two"),
        ([("one", "two", "three")], "one, two and three"),
        ([("one", "two")], "one and two"),
        ([("one",)], "one"),
        ([{"one": 1, "two": 2}.keys()], "one and two"),
        ([(x for x in ["one", "two", "three"])], "one, two and three"),
        ([range(1, 4)], "1, 2 and 3"),
    ],
)
def test_natural_list(test_args: Iterable[Any], expected: str) -> None:
    assert humanize.natural_list(*test_args) == expected


@pytest.mark.parametrize(
    "items, conjunction, expected",
    [
        (["red", "green", "blue"], "or", "red, green or blue"),
        (["red", "green"], "or", "red or green"),
        (["red"], "or", "red"),
        ([], "or", ""),
        ([1, 2, 3], "and/or", "1, 2 and/or 3"),
        (["a", "b", "c"], "", "a, b  c"),
    ],
)
def test_natural_list_conjunction(
    items: Iterable[Any], conjunction: str, expected: str
) -> None:
    assert humanize.natural_list(items, conjunction=conjunction) == expected


def test_natural_list_default_conjunction_is_and() -> None:
    assert humanize.natural_list(["a", "b", "c"]) == humanize.natural_list(
        ["a", "b", "c"], conjunction="and"
    )


@pytest.mark.parametrize("bad_conjunction", [None, 1, ["or"]])
def test_natural_list_bad_conjunction(bad_conjunction: Any) -> None:
    with pytest.raises(TypeError):
        humanize.natural_list(["a", "b"], conjunction=bad_conjunction)


def test_natural_list_conjunction_with_generator() -> None:
    items = (x for x in ["one", "two", "three"])
    assert humanize.natural_list(items, conjunction="or") == "one, two or three"
