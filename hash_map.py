"""Hash map using separate chaining and dynamic resizing.

Keys may be any str or int (including integers wider than 64 bits).
Hashing is FNV-1a (64-bit) over the UTF-8 bytes of the key's text form.
"""
from typing import Any, Iterator, Optional, Tuple

_FNV_OFFSET = 0xCBF29CE484222325
_FNV_PRIME = 0x100000001B3
_MASK_64 = 0xFFFFFFFFFFFFFFFF


def fnv1a(key: Any) -> int:
    value = _FNV_OFFSET
    for byte in str(key).encode("utf-8"):
        value = ((value ^ byte) * _FNV_PRIME) & _MASK_64
    return value


class _Entry:
    __slots__ = ("key", "value", "next")

    def __init__(self, key: Any, value: Any, next_entry: Optional["_Entry"]) -> None:
        self.key = key
        self.value = value
        self.next = next_entry


class HashMap:
    MAX_LOAD = 0.75

    def __init__(self, capacity: int = 16) -> None:
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self._buckets: list = [None] * capacity
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Any) -> bool:
        return self._find(key) is not None

    def __getitem__(self, key: Any) -> Any:
        entry = self._find(key)
        if entry is None:
            raise KeyError(key)
        return entry.value

    def __setitem__(self, key: Any, value: Any) -> None:
        self.put(key, value)

    def __delitem__(self, key: Any) -> None:
        self.remove(key)

    def __iter__(self) -> Iterator[Any]:
        for key, _ in self.items():
            yield key

    def _index(self, key: Any) -> int:
        return fnv1a(key) % len(self._buckets)

    def _find(self, key: Any) -> Optional[_Entry]:
        entry = self._buckets[self._index(key)]
        while entry:
            if entry.key == key:
                return entry
            entry = entry.next
        return None

    def get(self, key: Any, default: Any = None) -> Any:
        """Average O(1), worst case O(n) if every key collides."""
        entry = self._find(key)
        return default if entry is None else entry.value

    def put(self, key: Any, value: Any) -> None:
        """Average O(1) amortised (resize is O(n) but rare)."""
        entry = self._find(key)
        if entry:
            entry.value = value
            return
        if (self._size + 1) / len(self._buckets) > self.MAX_LOAD:
            self._resize(len(self._buckets) * 2)
        index = self._index(key)
        self._buckets[index] = _Entry(key, value, self._buckets[index])
        self._size += 1

    def remove(self, key: Any) -> Any:
        """Average O(1). Raises KeyError if absent."""
        index = self._index(key)
        prev, entry = None, self._buckets[index]
        while entry:
            if entry.key == key:
                if prev:
                    prev.next = entry.next
                else:
                    self._buckets[index] = entry.next
                self._size -= 1
                return entry.value
            prev, entry = entry, entry.next
        raise KeyError(key)

    def items(self) -> Iterator[Tuple[Any, Any]]:
        for head in self._buckets:
            entry = head
            while entry:
                yield entry.key, entry.value
                entry = entry.next

    def values(self) -> Iterator[Any]:
        for _, value in self.items():
            yield value

    def _resize(self, new_capacity: int) -> None:
        old = self._buckets
        self._buckets = [None] * new_capacity
        for head in old:
            entry = head
            while entry:
                nxt = entry.next
                index = self._index(entry.key)
                entry.next = self._buckets[index]
                self._buckets[index] = entry
                entry = nxt

    @property
    def capacity(self) -> int:
        return len(self._buckets)

    @property
    def capacity(self) -> int:
        return len(self._buckets)

    @property
    def load_factor(self) -> float:
        """Return the current load factor."""
        return self._size / self.capacity
