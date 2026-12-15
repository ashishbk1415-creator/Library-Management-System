"""Singly linked list with a tail pointer (O(1) append, O(1) prepend)."""
from typing import Any, Callable, Iterator, Optional


class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value: Any, next_node: Optional["_Node"] = None) -> None:
        self.value = value
        self.next = next_node


class LinkedList:
    def __init__(self) -> None:
        self._head: Optional[_Node] = None
        self._tail: Optional[_Node] = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        node = self._head
        while node:
            yield node.value
            node = node.next

    def is_empty(self) -> bool:
        return self._size == 0

    def prepend(self, value: Any) -> None:
        """O(1)."""
        self._head = _Node(value, self._head)
        if self._tail is None:
            self._tail = self._head
        self._size += 1

    def append(self, value: Any) -> None:
        """O(1) thanks to the tail pointer."""
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def pop_front(self) -> Any:
        """O(1). Raises IndexError when empty."""
        if self._head is None:
            raise IndexError("pop from empty list")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek_front(self) -> Any:
        if self._head is None:
            raise IndexError("peek at empty list")
        return self._head.value

    def remove_first(self, predicate: Callable[[Any], bool]) -> Any:
        """O(n). Remove and return first value matching predicate; KeyError if none."""
        prev, node = None, self._head
        while node:
            if predicate(node.value):
                if prev:
                    prev.next = node.next
                else:
                    self._head = node.next
                if node is self._tail:
                    self._tail = prev
                self._size -= 1
                return node.value
            prev, node = node, node.next
        raise KeyError("no matching element")

    def find(self, predicate: Callable[[Any], bool]) -> Optional[Any]:
        """O(n)."""
        for value in self:
            if predicate(value):
                return value
        return None

"""Singly linked list with a tail pointer (O(1) append, O(1) prepend)."""
from typing import Any, Callable, Iterator, Optional


class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value: Any, next_node: Optional["_Node"] = None) -> None:
        self.value = value
        self.next = next_node


class LinkedList:
    def __init__(self) -> None:
        self._head: Optional[_Node] = None
        self._tail: Optional[_Node] = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        node = self._head
        while node:
            yield node.value
            node = node.next

    def is_empty(self) -> bool:
        return self._size == 0

    def prepend(self, value: Any) -> None:
        """O(1)."""
        self._head = _Node(value, self._head)
        if self._tail is None:
            self._tail = self._head
        self._size += 1

    def append(self, value: Any) -> None:
        """O(1) thanks to the tail pointer."""
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def pop_front(self) -> Any:
        """O(1). Raises IndexError when empty."""
        if self._head is None:
            raise IndexError("pop from empty list")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek_front(self) -> Any:
        if self._head is None:
            raise IndexError("peek at empty list")
        return self._head.value

    def remove_first(self, predicate: Callable[[Any], bool]) -> Any:
        """O(n). Remove and return first value matching predicate; KeyError if none."""
        prev, node = None, self._head
        while node:
            if predicate(node.value):
                if prev:
                    prev.next = node.next
                else:
                    self._head = node.next
                if node is self._tail:
                    self._tail = prev
                self._size -= 1
                return node.value
            prev, node = node, node.next
        raise KeyError("no matching element")

    def find(self, predicate: Callable[[Any], bool]) -> Optional[Any]:
        """O(n)."""
        for value in self:
            if predicate(value):
                return value
        return None
