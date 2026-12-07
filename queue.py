"""FIFO queue (used for book reservations) built on the linked list."""
from typing import Any, Callable, Iterator

from .linked_list import LinkedList


class Queue:
    def __init__(self) -> None:
        self._items = LinkedList()

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Any]:
        return iter(self._items)

    def is_empty(self) -> bool:
        return self._items.is_empty()

    def enqueue(self, value: Any) -> None:
        """O(1)."""
        self._items.append(value)

    def dequeue(self) -> Any:
        """O(1). Raises IndexError when empty."""
        return self._items.pop_front()

    def peek(self) -> Any:
        return self._items.peek_front()

    def remove(self, predicate: Callable[[Any], bool]) -> Any:
        """O(n): cancel a reservation anywhere in the queue."""
        return self._items.remove_first(predicate)
