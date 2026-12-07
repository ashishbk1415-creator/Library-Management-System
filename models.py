"""Plain data records used by the library."""
from dataclasses import dataclass, field
from datetime import date

from .linked_list import LinkedList
from .queue import Queue


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available: int
    reservations: Queue = field(default_factory=Queue)


@dataclass
class Loan:
    isbn: str
    member_id: str
    borrowed_on: date
    due_on: date


@dataclass
class Member:
    member_id: str
    name: str
    loans: LinkedList = field(default_factory=LinkedList)
