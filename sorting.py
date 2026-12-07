"""Stable merge sort (O(n log n) in best, average and worst case)."""
from typing import Any, Callable, List, Optional, Sequence


def merge_sort(items: Sequence[Any], key: Optional[Callable[[Any], Any]] = None,
               reverse: bool = False) -> List[Any]:
    """Return a new sorted list; the input is not modified. O(n) extra space."""
    key = key or (lambda x: x)
    data = list(items)
    if len(data) < 2:
        return data
    result = _sort(data, key)
    if reverse:
        result.reverse()
    return result


def _sort(data: List[Any], key: Callable[[Any], Any]) -> List[Any]:
    if len(data) <= 1:
        return data
    mid = len(data) // 2
    return _merge(_sort(data[:mid], key), _sort(data[mid:], key), key)


def _merge(left: List[Any], right: List[Any], key: Callable[[Any], Any]) -> List[Any]:
    merged: List[Any] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):  # strict '<' keeps the sort stable
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
