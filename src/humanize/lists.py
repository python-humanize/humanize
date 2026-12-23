"""Lists related humanization."""

from __future__ import annotations

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterable
    from typing import Any

__all__ = ["natural_list"]


def natural_list(items: Iterable[Any], conjunction: str = "and") -> str:
    """Natural list.

    Convert an iterable of items into a human-readable string with commas and a
    conjunction. The conjunction is 'and' by default and can be changed.

    Examples:
        >>> natural_list(["one", "two", "three"])
        'one, two and three'
        >>> natural_list(["one", "two"])
        'one and two'
        >>> natural_list(["one"])
        'one'
        >>> natural_list(["red", "green", "blue"], conjunction="or")
        'red, green or blue'

    Args:
        items (Iterable): An iterable of items.
        conjunction (str): The word placed before the last item. Defaults to 'and'.

    Returns:
        str: A string with commas and the conjunction in the right places.

    Raises:
        TypeError: If `conjunction` is not a string.
    """
    if not isinstance(conjunction, str):
        msg = "conjunction must be a string"
        raise TypeError(msg)

    item_list = [str(item) for item in items]
    if not item_list:
        return ""
    if len(item_list) == 1:
        return item_list[0]
    elif len(item_list) == 2:
        return f"{item_list[0]} {conjunction} {item_list[1]}"
    else:
        return ", ".join(item_list[:-1]) + f" {conjunction} {item_list[-1]}"
