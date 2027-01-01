"""A bool is not a number: it must not be formatted as one (#556)."""

from __future__ import annotations

import pytest

import humanize


@pytest.mark.parametrize(
    "func",
    [
        humanize.naturalsize,
        humanize.intcomma,
        humanize.ordinal,
        humanize.intword,
        humanize.metric,
        humanize.apnumber,
        humanize.scientific,
        humanize.fractional,
    ],
)
@pytest.mark.parametrize("value", [True, False])
def test_a_bool_raises_type_error(func, value):
    # bool subclasses int, so every one of these silently formatted it as 1/0.
    with pytest.raises(TypeError):
        func(value)


def test_real_numbers_are_unaffected():
    assert humanize.intcomma(1234) == "1,234"
    assert humanize.ordinal(1) == "1st"
    assert humanize.naturalsize(1000) == "1.0 kB"
    assert humanize.metric(1500, "V") == "1.50 kV"
    assert humanize.intword(1_200_000) == "1.2 million"
    assert humanize.apnumber(1) == "one"


def test_numeric_strings_still_work_where_documented():
    # value can be a str of digits; only the bool case changes.
    assert humanize.naturalsize("1") == "1 Byte"
    assert humanize.ordinal("4") == "4th"


@pytest.mark.parametrize("func", [humanize.ordinal, humanize.intword])
def test_an_integer_beyond_the_float_range_still_returns_a_string(func):
    # float(10**400) raises OverflowError, which was not in the except tuple,
    # even though the value is a perfectly ordinary int (#419).
    value = 10**400 + 123
    result = func(value)
    assert isinstance(result, str)
    assert result
