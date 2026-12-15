"""Facade tying the data structures together.

Data structure roles (see report):
  HashMap    isbn -> Book, member_id -> Member, loan key -> Loan   (O(1) lookup)
  AVLTree    (title, isbn) ordered index for prefix search         (O(log n + k))
  Queue      per-book FIFO reservations                            (O(1) enqueue/dequeue)
  LinkedList per-member current loans                              (small, frequently changing)
  merge_sort stable sorted listings and overdue reports            (O(n log n))
"""
from datetime import date, timedelta
from typing import List, Optional

from .avl_tree import AVLTree
from .hash_map import HashMap
from .models import Book, Loan, Member
from .sorting import merge_sort

LOAN_DAYS = 14
MAX_LOANS = 5


class LibraryError(Exception):
    """Raised for any rule violation (unknown id, no copies, limit reached...)."""


class Library:
    def __init__(self) -> None:
        self._books = HashMap()
        self._members = HashMap()
        self._loans = HashMap()          # "member|isbn" -> Loan
        self._title_index = AVLTree()    # (title.lower(), isbn) -> isbn

    # ---- catalogue -------------------------------------------------
    def add_book(self, isbn: str, title: str, author: str, copies: int = 1) -> Book:
        isbn = str(isbn)
        if not isbn or not title.strip():
            raise LibraryError("ISBN and title are required")
        if copies < 1:
            raise LibraryError("copies must be at least 1")
        existing = self._books.get(isbn)
        if existing:  # restocking an existing title
            existing.total_copies += copies
            existing.available += copies
            return existing
        book = Book(isbn, title.strip(), author.strip(), copies, copies)
        self._books[isbn] = book
        self._title_index.insert((book.title.lower(), isbn), isbn)
        return book

    def remove_book(self, isbn: str) -> None:
  isbn = str(isbn)  
  book = self._require_book(isbn)

    if book.available != book.total_copies or not book.reservations.is_empty():
        raise LibraryError("cannot remove a book that is on loan or reserved")

    self._books.remove(isbn)
    self._title_index.delete((book.title.lower(), isbn))

    def find_by_isbn(self, isbn: str) -> Optional[Book]:
        return self._books.get(str(isbn))

    def search_title_prefix(self, prefix: str) -> List[Book]:
        p = prefix.lower()
        hits = self._title_index.range((p, ""), (p + "\U0010ffff", "\U0010ffff"))
        return [self._books[isbn] for _, isbn in hits]

    def list_books(self, by: str = "title", reverse: bool = False) -> List[Book]:
        keys = {"title": lambda b: b.title.lower(),
                "author": lambda b: (b.author.lower(), b.title.lower()),
                "available": lambda b: b.available}
        if by not in keys:
            raise LibraryError(f"cannot sort by {by!r}")
        return merge_sort(list(self._books.values()), key=keys[by], reverse=reverse)

    # ---- members ---------------------------------------------------
    def add_member(self, member_id: str, name: str) -> Member:
        member_id = str(member_id)
        if member_id in self._members:
            raise LibraryError("member already exists")
        member = Member(member_id, name)
        self._members[member_id] = member
        return member

    def list_members(self) -> List[Member]:
        return merge_sort(list(self._members.values()), key=lambda m: m.member_id)

    def loans_of(self, member_id: str) -> List[Loan]:
        return list(self._require_member(member_id).loans)

    # ---- circulation -----------------------------------------------
    def borrow(self, isbn: str, member_id: str, today: Optional[date] = None) -> Loan:
        today = today or date.today()
        book, member = self._require_book(isbn), self._require_member(member_id)
        if self._loan_key(member_id, isbn) in self._loans:
            raise LibraryError("member already has this book")
        if len(member.loans) >= MAX_LOANS:
            raise LibraryError("loan limit reached")
        if book.available == 0:
            raise LibraryError("no copies available; reserve instead")
        if not book.reservations.is_empty() and book.reservations.peek() != member_id:
            raise LibraryError("book is reserved for another member")
        if not book.reservations.is_empty():
            book.reservations.dequeue()
        return self._issue(book, member, today)

    def return_book(self, isbn: str, member_id: str, today: Optional[date] = None) -> Optional[Loan]:
        """Return a copy. If someone is waiting, their loan is issued
        immediately and returned; otherwise returns None."""
        today = today or date.today()
        book, member = self._require_book(isbn), self._require_member(member_id)
        try:
            member.loans.remove_first(lambda l: l.isbn == isbn)
        except KeyError:
            raise LibraryError("member does not hold this book") from None
        self._loans.remove(self._loan_key(member_id, isbn))
        book.available += 1
        while not book.reservations.is_empty():
            next_id = book.reservations.dequeue()
            next_member = self._members.get(next_id)
            if next_member and len(next_member.loans) < MAX_LOANS:
                return self._issue(book, next_member, today)
        return None

    def reserve(self, isbn: str, member_id: str) -> int:
        """Join the FIFO queue; returns queue position (1 = next)."""
        book, _ = self._require_book(isbn), self._require_member(member_id)
        if book.available > 0:
            raise LibraryError("copies are available; borrow instead")
        if any(m == member_id for m in book.reservations):
            raise LibraryError("already reserved")
        if self._loan_key(member_id, isbn) in self._loans:
            raise LibraryError("member already has this book")
        book.reservations.enqueue(member_id)
        return len(book.reservations)

    def overdue(self, today: Optional[date] = None) -> List[Loan]:
        today = today or date.today()
        late = [l for l in self._loans.values() if l.due_on < today]
        return merge_sort(late, key=lambda l: (l.due_on, l.member_id))

    # ---- helpers ---------------------------------------------------
    @staticmethod
    def _loan_key(member_id: str, isbn: str) -> str:
        return f"{member_id}|{isbn}"

    def _issue(self, book: Book, member: Member, today: date) -> Loan:
        loan = Loan(book.isbn, member.member_id, today, today + timedelta(days=LOAN_DAYS))
        member.loans.append(loan)
        self._loans[self._loan_key(member.member_id, book.isbn)] = loan
        book.available -= 1
        return loan

    def _require_book(self, isbn: str) -> Book:
        book = self._books.get(str(isbn))
        if book is None:
            raise LibraryError(f"unknown ISBN {isbn}")
        return book

    def _require_member(self, member_id: str) -> Member:
        member = self._members.get(str(member_id))
        if member is None:
            raise LibraryError(f"unknown member {member_id}")
        return member

    def __len__(self) -> int:
        return len(self._books)

