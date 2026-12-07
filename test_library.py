import unittest
from datetime import date, timedelta

from library import Library, LibraryError

D0 = date(2026, 10, 1)


class TestLibrary(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.lib.add_book("1", "Algorithms", "Sedgewick", 1)
        self.lib.add_book("2", "Algebra", "Lang", 2)
        self.lib.add_book("3", "Calculus", "Stewart", 1)
        for m in ("A", "B", "C"):
            self.lib.add_member(m, m)

    def test_empty_library(self):
        lib = Library()
        self.assertEqual(lib.list_books(), [])
        self.assertEqual(lib.search_title_prefix("a"), [])
        self.assertEqual(lib.overdue(), [])
        self.assertIsNone(lib.find_by_isbn("1"))

    def test_validation(self):
        with self.assertRaises(LibraryError):
            self.lib.add_book("9", "  ", "x")
        with self.assertRaises(LibraryError):
            self.lib.add_book("9", "T", "x", copies=0)
        with self.assertRaises(LibraryError):
            self.lib.add_member("A", "dup")
        with self.assertRaises(LibraryError):
            self.lib.borrow("nope", "A")
        with self.assertRaises(LibraryError):
            self.lib.borrow("1", "nobody")

    def test_search_prefix_case_insensitive(self):
        titles = [b.title for b in self.lib.search_title_prefix("AL")]
        self.assertEqual(titles, ["Algebra", "Algorithms"])
        self.assertEqual(self.lib.search_title_prefix("zzz"), [])

    def test_sorted_listings(self):
        self.assertEqual([b.title for b in self.lib.list_books("title")],
                         ["Algebra", "Algorithms", "Calculus"])
        self.assertEqual([b.author for b in self.lib.list_books("author", reverse=True)],
                         ["Stewart", "Sedgewick", "Lang"])
        with self.assertRaises(LibraryError):
            self.lib.list_books("colour")

    def test_borrow_due_date_and_return(self):
        loan = self.lib.borrow("1", "A", D0)
        self.assertEqual(loan.due_on, D0 + timedelta(days=14))
        self.assertEqual(self.lib.find_by_isbn("1").available, 0)
        self.assertIsNone(self.lib.return_book("1", "A", D0))
        self.assertEqual(self.lib.find_by_isbn("1").available, 1)

    def test_no_copies_and_duplicate_loan(self):
        self.lib.borrow("1", "A", D0)
        with self.assertRaises(LibraryError):
            self.lib.borrow("1", "B", D0)
        self.lib.borrow("2", "A", D0)
        with self.assertRaises(LibraryError):
            self.lib.borrow("2", "A", D0)

    def test_loan_limit(self):
        for i in range(10, 16):
            self.lib.add_book(str(i), f"T{i}", "x")
        for i in range(10, 15):
            self.lib.borrow(str(i), "A", D0)
        with self.assertRaises(LibraryError):
            self.lib.borrow("15", "A", D0)

    def test_reservation_fifo_autoissue(self):
        self.lib.borrow("1", "A", D0)
        self.assertEqual(self.lib.reserve("1", "B"), 1)
        self.assertEqual(self.lib.reserve("1", "C"), 2)
        with self.assertRaises(LibraryError):
            self.lib.reserve("1", "B")
        nxt = self.lib.return_book("1", "A", D0)
        self.assertEqual(nxt.member_id, "B")
        self.assertEqual(self.lib.find_by_isbn("1").available, 0)
        self.assertEqual(self.lib.return_book("1", "B", D0).member_id, "C")

    def test_cannot_reserve_when_available(self):
        with self.assertRaises(LibraryError):
            self.lib.reserve("1", "A")

    def test_return_not_held(self):
        with self.assertRaises(LibraryError):
            self.lib.return_book("1", "A")

    def test_overdue_sorted(self):
        self.lib.borrow("1", "B", D0 + timedelta(days=3))
        self.lib.borrow("3", "A", D0)
        late = self.lib.overdue(D0 + timedelta(days=30))
        self.assertEqual([l.member_id for l in late], ["A", "B"])
        self.assertEqual(self.lib.overdue(D0 + timedelta(days=5)), [])

    def test_remove_book(self):
        self.lib.borrow("3", "A", D0)
        with self.assertRaises(LibraryError):
            self.lib.remove_book("3")
        self.lib.return_book("3", "A", D0)
        self.lib.remove_book("3")
        self.assertIsNone(self.lib.find_by_isbn("3"))
        self.assertEqual(self.lib.search_title_prefix("calc"), [])

    def test_restock_and_big_isbn(self):
        self.lib.add_book("1", "Algorithms", "Sedgewick", 2)
        self.assertEqual(self.lib.find_by_isbn("1").total_copies, 3)
        big = str(2 ** 100)
        self.lib.add_book(big, "Big", "x")
        self.assertEqual(self.lib.find_by_isbn(int(big)).title, "Big")

    def test_scale_10k_books(self):
        lib = Library()
        for i in range(10_000):
            lib.add_book(str(i), f"Title {i:05d}", "x")
        self.assertEqual(len(lib.search_title_prefix("title 0999")), 10)
        self.assertEqual(len(lib), 10_000)


if __name__ == "__main__":
    unittest.main()
