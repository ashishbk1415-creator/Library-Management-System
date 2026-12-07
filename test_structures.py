import random
import unittest

from library.avl_tree import AVLTree
from library.hash_map import HashMap
from library.linked_list import LinkedList
from library.queue import Queue
from library.sorting import merge_sort


class TestHashMap(unittest.TestCase):
    def test_empty(self):
        m = HashMap()
        self.assertEqual(len(m), 0)
        self.assertIsNone(m.get("x"))
        with self.assertRaises(KeyError):
            m["x"]
        with self.assertRaises(KeyError):
            m.remove("x")

    def test_put_get_update_remove(self):
        m = HashMap()
        m["a"] = 1
        m["a"] = 2
        self.assertEqual(m["a"], 2)
        self.assertEqual(len(m), 1)
        self.assertEqual(m.remove("a"), 2)
        self.assertNotIn("a", m)

    def test_null_and_zero_values(self):
        m = HashMap()
        m["zero"], m["none"] = 0, None
        self.assertIn("none", m)
        self.assertEqual(m["zero"], 0)
        self.assertIsNone(m["none"])

    def test_collisions_and_resize(self):
        m = HashMap(capacity=1)
        for i in range(200):
            m[f"k{i}"] = i
        self.assertGreater(m.capacity, 1)
        self.assertTrue(all(m[f"k{i}"] == i for i in range(200)))

    def test_big_integers_over_64_bits(self):
        m = HashMap()
        big = [2 ** 64 + 1, 2 ** 100, -(2 ** 127), 10 ** 40]
        for k in big:
            m[k] = str(k)
        self.assertTrue(all(m[k] == str(k) for k in big))

    def test_one_million(self):
        m = HashMap()
        n = 1_000_000
        for i in range(n):
            m.put(i, i)
        self.assertEqual(len(m), n)
        self.assertEqual(m[999_999], 999_999)
        self.assertEqual(m.get(n), None)


class TestLinkedListQueue(unittest.TestCase):
    def test_empty_errors(self):
        self.assertRaises(IndexError, LinkedList().pop_front)
        self.assertRaises(IndexError, Queue().dequeue)
        self.assertRaises(IndexError, Queue().peek)

    def test_list_ops(self):
        ll = LinkedList()
        for v in (2, 3):
            ll.append(v)
        ll.prepend(1)
        self.assertEqual(list(ll), [1, 2, 3])
        ll.remove_first(lambda v: v == 3)  # tail removal
        ll.append(4)                        # tail pointer still valid
        self.assertEqual(list(ll), [1, 2, 4])
        self.assertRaises(KeyError, ll.remove_first, lambda v: v == 99)

    def test_queue_fifo_and_cancel(self):
        q = Queue()
        for v in "abc":
            q.enqueue(v)
        q.remove(lambda v: v == "b")
        self.assertEqual([q.dequeue(), q.dequeue()], ["a", "c"])
        self.assertTrue(q.is_empty())


class TestMergeSort(unittest.TestCase):
    def test_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([1]), [1])
        self.assertEqual(merge_sort([0, 0, 0]), [0, 0, 0])
        self.assertEqual(merge_sort([3, 1, 2], reverse=True), [3, 2, 1])

    def test_does_not_mutate_and_is_stable(self):
        data = [(1, "b"), (0, "x"), (1, "a")]
        out = merge_sort(data, key=lambda t: t[0])
        self.assertEqual(out, [(0, "x"), (1, "b"), (1, "a")])
        self.assertEqual(data[0], (1, "b"))

    def test_big_integers(self):
        data = [2 ** 100, -(2 ** 90), 5, 2 ** 64]
        self.assertEqual(merge_sort(data), sorted(data))

    def test_random_matches_builtin(self):
        random.seed(1)
        data = [random.randint(-1000, 1000) for _ in range(5000)]
        self.assertEqual(merge_sort(data), sorted(data))

    def test_one_million(self):
        random.seed(2)
        data = [random.random() for _ in range(1_000_000)]
        self.assertEqual(merge_sort(data), sorted(data))


class TestAVL(unittest.TestCase):
    def test_empty(self):
        t = AVLTree()
        self.assertEqual(len(t), 0)
        self.assertEqual(list(t.in_order()), [])
        self.assertEqual(t.range(0, 10), [])
        self.assertRaises(KeyError, t.delete, 1)

    def test_sorted_insert_stays_balanced(self):
        t = AVLTree()
        n = 100_000
        for i in range(n):  # worst case for an unbalanced BST
            t.insert(i, i)
        self.assertEqual(len(t), n)
        self.assertLessEqual(t.height(), 1.45 * 17 + 1)  # AVL bound ~1.44 log2(n)

    def test_insert_delete_inorder(self):
        random.seed(3)
        keys = random.sample(range(10_000), 2_000)
        t = AVLTree()
        for k in keys:
            t.insert(k, k)
        for k in keys[:1000]:
            t.delete(k)
        remaining = sorted(keys[1000:])
        self.assertEqual([k for k, _ in t.in_order()], remaining)
        self.assertEqual(len(t), 1000)

    def test_range_and_duplicates(self):
        t = AVLTree()
        for k in (5, 1, 9, 3, 7, 5):
            t.insert(k, k)
        self.assertEqual(len(t), 5)
        self.assertEqual([k for k, _ in t.range(3, 7)], [3, 5, 7])


if __name__ == "__main__":
    unittest.main()
