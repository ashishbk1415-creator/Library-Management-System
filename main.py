"""Small command-line demo: python main.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import date, timedelta

from library import Library, LibraryError


def main() -> None:
    lib = Library()
    lib.add_book("9780262046305", "Introduction to Algorithms", "Cormen et al.", 2)
    lib.add_book("9780321573513", "Algorithms", "Sedgewick and Wayne", 1)
    lib.add_book("9781118290279", "Data Structures and Algorithms in Python", "Goodrich et al.")
    for mid, name in (("S001", "Asha"), ("S002", "Ben"), ("S003", "Chloe")):
        lib.add_member(mid, name)

    print("Prefix 'algo':", [b.title for b in lib.search_title_prefix("algo")])
    lib.borrow("9780321573513", "S001", today=date.today() - timedelta(days=20))
    try:
        lib.borrow("9780321573513", "S002")
    except LibraryError as err:
        print("Borrow refused:", err)
    print("Queue position:", lib.reserve("9780321573513", "S002"))
    print("Overdue:", [(l.member_id, l.isbn, str(l.due_on)) for l in lib.overdue()])
    nxt = lib.return_book("9780321573513", "S001")
    print("Auto-issued to:", nxt.member_id if nxt else None)
    print("Sorted by title:", [b.title for b in lib.list_books("title")])


if __name__ == "__main__":
    main()
