# COM5013 CW1: Data Structures and Algorithms for a University Library System

## 1. Scenario

The system manages a university library of up to tens of thousands of titles and several thousand members. Required features: (i) look up a book by ISBN; (ii) search titles by prefix; (iii) sorted catalogue listings; (iv) borrow and return with a 14-day due date and a five-loan limit; (v) first-come-first-served reservations when no copy is free; (vi) an overdue report. Reads dominate writes, and ISBN lookup occurs on every transaction, so lookup cost is the main design driver.

## 2. Performance of candidate options (LO1)

Let *n* be the number of items and *k* the number of results.

| Operation | Option | Best | Average | Worst |
|---|---|---|---|---|
| Lookup by key | Unsorted array | O(1) | O(n) | O(n) |
| | Sorted array + binary search | O(1) | O(log n) | O(log n) |
| | Hash map (chaining) | O(1) | O(1) | O(n) |
| | Hash map (open addressing) | O(1) | O(1) | O(n) |
| | Unbalanced BST | O(1) | O(log n) | O(n) |
| | AVL tree | O(1) | O(log n) | O(log n) |
| Insert | Sorted array | O(1) | O(n) | O(n) |
| | AVL tree | O(log n) | O(log n) | O(log n) |
| Prefix search | Hash map | O(n) | O(n) | O(n) |
| | AVL tree (range query) | O(log n) | O(log n + k) | O(log n + k) |
| Sorting | Bubble / insertion | O(n) | O(n²) | O(n²) |
| | Quick sort | O(n log n) | O(n log n) | O(n²) |
| | Merge sort | O(n log n) | O(n log n) | O(n log n) |
| Queue | Array (`pop(0)`) dequeue | O(n) | O(n) | O(n) |
| | Linked list with tail | O(1) | O(1) | O(1) |

These bounds follow Cormen *et al.* (2022) and Sedgewick and Wayne (2011). Hash-map worst case arises when every key collides; with a good hash and load factor kept below 0.75, expected chain length is constant (Cormen *et al.*, 2022). An unbalanced BST degenerates to a linked list on sorted input, which is realistic here because ISBNs are often added in batches. AVL trees remove this risk by keeping height at most about 1.44 log₂ *n* (Adelson-Velsky and Landis, 1962).

I confirmed the theory empirically (Python, one machine, `benchmarks.py`). Sorting random data: at *n* = 5,000 bubble sort took 801 ms, insertion sort 312 ms and merge sort 8 ms; at *n* = 100,000 merge sort took 239 ms, whereas a standard bubble sort on 100,000 elements can require approximately 5 billion comparisons in the worst case. For 1,000 lookups at *n* = 100,000, a linear scan took 292 ms against 1.2 ms (hash map) and 1.5 ms (AVL). Inserting 50,000 keys in sorted order gave an AVL height of 16, against 50,000 for an unbalanced BST.

## 3. Justification of choices (LO2)

**ISBN, member and loan lookup: hash map with separate chaining.** Every circulation transaction begins with a key lookup, so O(1) average access (against O(log n) for trees) matters most. I rejected open addressing because it degrades sharply as load rises, and deletion needs tombstones (Sedgewick and Wayne, 2011); books are removed from the catalogue, and chaining deletes cleanly. Chaining costs extra pointer memory, which is negligible at this scale. The map doubles capacity above load 0.75, giving amortised O(1) insertion, and uses FNV-1a hashing over the key text, so integers wider than 64 bits (tested up to 2¹²⁷) work without overflow.

**Title search: AVL tree.** A hash map cannot answer "titles beginning *algo*" without scanning all *n* entries, and a sorted array makes every new acquisition O(n). The AVL tree supports O(log n) insertion and removal and O(log n + k) prefix retrieval through range queries on the key `(title, isbn)`. It also yields alphabetical order from an in-order traversal without sorting. I chose AVL over a plain BST for the guaranteed worst case, and over a red-black tree because AVL is more tightly balanced and so faster for read-heavy workloads such as a catalogue (Goodrich, Tamassia and Goldwasser, 2013). The cost is more rotations on insert, acceptable because acquisitions are rare.

**Reservations: linked-list-backed queue.** Fairness requires FIFO. A Python list's `pop(0)` is O(n), whereas a singly linked list with head and tail pointers gives O(1) enqueue and dequeue. Cancelling a mid-queue reservation is O(n), but queues per title are short.

**Member loans: linked list.** Loans are capped at five, and items are removed from arbitrary positions. With *n* ≤ 5, asymptotic differences are irrelevant, and a linked list avoids element shifting and fixed-size allocation, so I selected it for its simplicity of insertion and removal in the middle, as the brief suggests.

**Sorted listings and overdue report: merge sort.** Merge sort guarantees O(n log n) in every case, and it is stable, so sorting by author preserves title order within each author; quick sort offers neither guarantee (worst case O(n²) with poor pivots) and is unstable. Bubble sort is acceptable for 200 items but unusable at scale, as the measurements show. Merge sort's O(n) extra space is acceptable at library scale. The overdue report filters the loan map in O(n) and sorts only the late loans.

**Trade-offs and limitations.** Using both a hash map and an AVL tree stores each book reference twice, trading memory for fast access on two different query patterns, a reasonable exchange given modest data volumes. Python's built-in `dict` and `sorted` would be faster in practice (Timsort is implemented in C); the structures here are implemented from scratch because the module assesses understanding of their behaviour. A production system would use a database with B-tree indexes.

## 4. Implementation and testing (LO3)

The code is modular (`hash_map`, `avl_tree`, `linked_list`, `queue`, `sorting`, `library`) in PEP 8 style with docstrings stating complexity. 32 unit tests cover empty structures, zero/`None` values, collisions (capacity 1), integers over 64 bits, duplicate and missing keys, rule violations, FIFO fairness, stability, AVL balance after 100,000 sorted inserts, and 1,000,000 values for both the hash map and merge sort. Development history, issues and wiki are on GitHub (URL below).

## References

Adelson-Velsky, G.M. and Landis, E.M. (1962) 'An algorithm for the organization of information', *Proceedings of the USSR Academy of Sciences*, 146, pp. 263–266.

Cormen, T.H., Leiserson, C.E., Rivest, R.L. and Stein, C. (2022) *Introduction to Algorithms*. 4th edn. Cambridge, MA: MIT Press.

Goodrich, M.T., Tamassia, R. and Goldwasser, M.H. (2013) *Data Structures and Algorithms in Python*. Hoboken, NJ: Wiley.

Sedgewick, R. and Wayne, K. (2011) *Algorithms*. 4th edn. Upper Saddle River, NJ: Addison-Wesley.

GitHub repository: https://github.com/ashishbk1415-creator/Library-Management-System
