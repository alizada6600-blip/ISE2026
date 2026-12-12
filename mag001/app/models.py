import random
from werkzeug.security import generate_password_hash

from .db import execute, query_one, query_all, get_db


def create_user(username, full_name, password, initial_deposit=0.0):
    password_hash = generate_password_hash(password)
    cur = execute(
        "INSERT INTO users (username, full_name, password_hash) VALUES (?, ?, ?)",
        (username, full_name, password_hash),
    )
    user_id = cur.lastrowid
    account_number = generate_account_number()
    # ensure uniqueness in rare collision cases
    while query_one("SELECT id FROM accounts WHERE account_number = ?", (account_number,)):
        account_number = generate_account_number()
    execute(
        "INSERT INTO accounts (user_id, account_number, balance) VALUES (?, ?, ?)",
        (user_id, account_number, float(initial_deposit)),
    )
    account = get_account_by_user_id(user_id)
    if float(initial_deposit) > 0:
        execute(
            """
            INSERT INTO transactions (sender_account_id, recipient_account_id, amount, type, description)
            VALUES (NULL, ?, ?, 'DEPOSIT', ?)
            """,
            (account["id"], float(initial_deposit), "Initial deposit"),
        )
    return user_id


def generate_account_number():
    return "10" + "".join(str(random.randint(0, 9)) for _ in range(8))


def get_user_by_username(username):
    return query_one("SELECT * FROM users WHERE username = ?", (username,))


def get_user_by_id(user_id):
    return query_one("SELECT * FROM users WHERE id = ?", (user_id,))


def get_account_by_user_id(user_id):
    return query_one("SELECT * FROM accounts WHERE user_id = ?", (user_id,))


def get_account_by_number(account_number):
    return query_one("SELECT * FROM accounts WHERE account_number = ?", (account_number,))


def get_account_by_id(account_id):
    return query_one("SELECT * FROM accounts WHERE id = ?", (account_id,))

