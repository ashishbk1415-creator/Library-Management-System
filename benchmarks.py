"""Empirical timings backing the report: python benchmarks.py"""
import random
import time

from library.avl_tree import AVLTree
from library.hash_map import HashMap
from library.sorting import merge_sort


def bubble(a):
    a = list(a)
    for i in range(len(a)):
        swapped = False
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def insertion(a):
    a = list(a)
    for i in range(1, len(a)):
        v, j = a[i], i - 1
        while j >= 0 and a[j] > v:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = v
    return a


def timed(fn, *args):
    t = time.perf_counter()
    fn(*args)
    return (time.perf_counter() - t) * 1000


random.seed(0)
print("Sorting (ms), random data")
print(f"{'n':>7}{'bubble':>10}{'insertion':>11}{'merge':>9}")
for n in (200, 2_000, 5_000):
    d = [random.random() for _ in range(n)]
    print(f"{n:>7}{timed(bubble, d):>10.1f}{timed(insertion, d):>11.1f}{timed(merge_sort, d):>9.1f}")
d = [random.random() for _ in range(100_000)]
print(f"{100000:>7}{'(skipped)':>10}{'(skipped)':>11}{timed(merge_sort, d):>9.1f}")

print("\nLookup of 1,000 keys among n (ms)")
print(f"{'n':>8}{'linear scan':>13}{'hash map':>10}{'AVL':>8}")
for n in (1_000, 10_000, 100_000):
    keys = list(range(n))
    lst, hm, avl = keys[:], HashMap(), AVLTree()
    for k in keys:
        hm.put(k, k)
        avl.insert(k, k)
    probes = [random.randrange(n) for _ in range(1000)]
    lin = timed(lambda: [p in lst for p in probes])
    h = timed(lambda: [hm.get(p) for p in probes])
    a = timed(lambda: [avl.get(p) for p in probes])
    print(f"{n:>8}{lin:>13.2f}{h:>10.2f}{a:>8.2f}")

print("\nSorted-order insertion, n = 50,000: AVL height =", end=" ")
t = AVLTree()
for i in range(50_000):
    t.insert(i, i)
print(t.height(), "(unbalanced BST would be 50,000)")
