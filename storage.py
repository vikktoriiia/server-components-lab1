from itertools import count

from models import Category, Record, User

users: dict[int, User] = {}
categories: dict[int, Category] = {}
records: dict[int, Record] = {}

user_id_counter = count(1)
category_id_counter = count(1)
record_id_counter = count(1)
