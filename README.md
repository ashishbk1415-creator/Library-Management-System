# University Library Management System (COM5013 CW1)

Python 3.9+, standard library only.

    python main.py                # demo
    python -m unittest discover   # 35 tests (~10 s, includes 1,000,000-item cases)
    python benchmarks.py          # timings used in the report
    pip install -r requirements.txt && python app.py   # web UI at http://127.0.0.1:5000

| Module | Purpose |
|---|---|
| `hash_map.py` | Separate-chaining hash map, FNV-1a, auto-resize |
| `avl_tree.py` | Balanced tree: ordered title index, prefix range queries |
| `linked_list.py` / `queue.py` | Member loans / FIFO reservations |
| `sorting.py` | Stable merge sort |
| `library.py` | Facade enforcing library rules |

## Suggested GitHub workflow (commit as you actually work, one issue per item)
1. #1 Project skeleton + README  2. #2 Linked list + tests  3. #3 Queue + tests
4. #4 Hash map + collision/resize tests  5. #5 Merge sort + tests  6. #6 AVL tree + tests
7. #7 Library facade: catalogue/members  8. #8 Borrow/return/reserve  9. #9 Overdue report
10. #10 Scale tests + benchmarks  11. #11 Report and wiki (design decisions, test plan, bugs fixed)

Wiki pages: Design, Complexity table, Test plan, Bug log (e.g. AVL size counter double-compensation found by `test_insert_delete_inorder`).
