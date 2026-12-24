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
    "locale, items, expected",
    [
        ("zh_CN", ["北京", "上海"], "北京和上海"),
        ("zh_CN", ["北京", "上海", "广州"], "北京, 上海和广州"),
        ("de_DE", ["eins", "zwei"], "eins und zwei"),
        ("fr_FR", ["un", "deux", "trois"], "un, deux et trois"),
        ("zh_CN", ["北京"], "北京"),
    ],
)
def test_natural_list_localized_conjunction(
    locale: str, items: list[str], expected: str
) -> None:
    humanize.activate(locale)
    try:
        assert humanize.natural_list(items) == expected
    finally:
        humanize.deactivate()
