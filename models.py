from dataclasses import dataclass
from decimal import Decimal


@dataclass
class User:
    id: int
    name: str


@dataclass
class Category:
    id: int
    name: str


@dataclass
class Record:
    id: int
    user_id: int
    category_id: int
    created_at: str
    amount: Decimal
