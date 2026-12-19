"""Property-based tests for naturalsize using Hypothesis."""

from __future__ import annotations

from hypothesis import assume, given, settings
from hypothesis import strategies as st

import humanize



# Strategy for non-negative integers (naturalsize must never raise for these)
non_negative_integers = st.integers(min_value=0, max_value=10**100)

# Strategy for all integers (including negative)
all_integers = st.integers(min_value=-(10**100), max_value=10**100)


@given(non_negative_integers)
@settings(max_examples=200)
def test_naturalsize_no_raise_non_negative(value: int) -> None:
    """naturalsize must never raise for any non-negative integer."""
    result = humanize.naturalsize(value)
    assert isinstance(result, str)
    assert len(result) > 0


@given(all_integers)
@settings(max_examples=200)
def test_naturalsize_no_raise_all_integers(value: int) -> None:
    """naturalsize must never raise for any integer."""
    result = humanize.naturalsize(value)
    assert isinstance(result, str)
    assert len(result) > 0


@given(all_integers)
@settings(max_examples=200)
def test_naturalsize_symmetry(value: int) -> None:
    """naturalsize(-x) == '-' + naturalsize(x) for integers."""
    assume(value != 0)
    positive = humanize.naturalsize(abs(value))
    negative = humanize.naturalsize(-abs(value))
    assert negative == "-" + positive


@given(non_negative_integers)
@settings(max_examples=200)
def test_naturalsize_no_rounding_carry_1000(value: int) -> None:
    """naturalsize must never produce '1000.X' followed by a suffix."""
    assume(value > 1000)
    result = humanize.naturalsize(value)
    # After stripping the unit suffix, the mantissa must never be 1000.0
    # Check that "1000.0 " or "1000.0" (with suffix) does not appear
    for suffix in (
        " kB",
        " MB",
        " GB",
        " TB",
        " PB",
        " EB",
        " ZB",
        " YB",
        " RB",
        " QB",
    ):
        assert f"1000.0{suffix}" not in result
    for suffix in (
        " KiB",
        " MiB",
        " GiB",
        " TiB",
        " PiB",
        " EiB",
        " ZiB",
        " YiB",
        " RiB",
        " QiB",
    ):
        assert f"1000.0{suffix}" not in result
    for suffix in ("K", "M", "G", "T", "P", "E", "Z", "Y", "R", "Q"):
        assert f"1000.0{suffix}" not in result


@given(non_negative_integers)
@settings(max_examples=200)
def test_naturalsize_gnu_no_spaces(value: int) -> None:
    """GNU mode output must not contain spaces."""
    result = humanize.naturalsize(value, gnu=True)
    assert " " not in result


@given(non_negative_integers)
@settings(max_examples=200)
def test_naturalsize_binary_vs_decimal_different(value: int) -> None:
    """Binary and decimal modes produce different results for non-power-of-1000 values."""
    assume(value > 1000)
    assume(value % 1000 != 0)
    decimal_result = humanize.naturalsize(value, binary=False)
    binary_result = humanize.naturalsize(value, binary=True)
    # For values not divisible by 1000, the two modes should differ
    assert decimal_result != binary_result
