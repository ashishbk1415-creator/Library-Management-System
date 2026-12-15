"""Self-balancing AVL tree (Adelson-Velsky and Landis, 1962).

Guarantees O(log n) insert, delete and search; in-order traversal and
range queries return keys in sorted order.
"""
from typing import Any, Iterator, List, Optional, Tuple


class _Node:
    __slots__ = ("key", "value", "left", "right", "height")

    def __init__(self, key: Any, value: Any) -> None:
        self.key = key
        self.value = value
        self.left: Optional["_Node"] = None
        self.right: Optional["_Node"] = None
        self.height = 1


def _h(node: Optional[_Node]) -> int:
    return node.height if node else 0


def _update(node: _Node) -> None:
    node.height = 1 + max(_h(node.left), _h(node.right))


def _balance(node: _Node) -> int:
    return _h(node.left) - _h(node.right)


def _rotate_right(y: _Node) -> _Node:
    x = y.left
    y.left, x.right = x.right, y
    _update(y)
    _update(x)
    return x


def _rotate_left(x: _Node) -> _Node:
    y = x.right
    x.right, y.left = y.left, x
    _update(x)
    _update(y)
    return y


def _rebalance(node: _Node) -> _Node:
    _update(node)
    bal = _balance(node)
    if bal > 1:
        if _balance(node.left) < 0:
            node.left = _rotate_left(node.left)
        return _rotate_right(node)
    if bal < -1:
        if _balance(node.right) > 0:
            node.right = _rotate_right(node.right)
        return _rotate_left(node)
    return node


class AVLTree:
    def __init__(self) -> None:
        self._root: Optional[_Node] = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Any) -> bool:
        return self._get_node(key) is not None

    def height(self) -> int:
        return _h(self._root)

    def get(self, key: Any, default: Any = None) -> Any:
        node = self._get_node(key)
        return default if node is None else node.value

    def _get_node(self, key: Any) -> Optional[_Node]:
        node = self._root
        while node:
            if key == node.key:
                return node
            node = node.left if key < node.key else node.right
        return None

    def insert(self, key: Any, value: Any = None) -> None:
        """O(log n). Re-inserting an existing key replaces its value."""
        self._root = self._insert(self._root, key, value)

    def _insert(self, node: Optional[_Node], key: Any, value: Any) -> _Node:
        if node is None:
            self._size += 1
            return _Node(key, value)
        if key == node.key:
            node.value = value
            return node
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        else:
            node.right = self._insert(node.right, key, value)
        return _rebalance(node)

    def delete(self, key: Any) -> None:
        """O(log n). Raises KeyError if absent."""
        self._root = self._delete(self._root, key)

    def _delete(self, node: Optional[_Node], key: Any) -> Optional[_Node]:
        if node is None:
            raise KeyError(key)
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            if node.left is None or node.right is None:
                self._size -= 1
                return node.left or node.right
            successor = node.right
            while successor.left:
                successor = successor.left
            node.key, node.value = successor.key, successor.value
            node.right = self._delete(node.right, successor.key)
        return _rebalance(node)

    def in_order(self) -> Iterator[Tuple[Any, Any]]:
        """O(n). Iterative so deep trees cannot hit the recursion limit."""
        stack: List[_Node] = []
        node = self._root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            yield node.key, node.value
            node = node.right

    def range(self, low: Any, high: Any) -> List[Tuple[Any, Any]]:
        """All (key, value) with low <= key <= high. O(log n + k)."""
        out: List[Tuple[Any, Any]] = []
        self._range(self._root, low, high, out)
        return out

    def _range(self, node: Optional[_Node], low: Any, high: Any, out: list) -> None:
        if node is None:
            return
        if low < node.key:
            self._range(node.left, low, high, out)
        if low <= node.key <= high:
            out.append((node.key, node.value))
        if node.key < high:
            self._range(node.right, low, high, out)

       def clear(self) -> None:
        """Remove all items from the tree in O(1) time."""
        self._root = None
        self._size = 0
