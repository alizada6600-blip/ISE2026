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


def get_transactions_for_account(account_id, limit=50):
    return query_all(
        """
        SELECT t.*,
               sa.account_number AS sender_account_number,
               ra.account_number AS recipient_account_number
        FROM transactions t
        LEFT JOIN accounts sa ON sa.id = t.sender_account_id
        LEFT JOIN accounts ra ON ra.id = t.recipient_account_id
        WHERE (t.type IN ('TRANSFER_IN', 'DEPOSIT') AND t.recipient_account_id = ?)
           OR (t.type = 'TRANSFER_OUT' AND t.sender_account_id = ?)
        ORDER BY t.created_at DESC, t.id DESC
        LIMIT ?
        """,
        (account_id, account_id, limit),
    )


def get_beneficiaries(user_id):
    return query_all(
        """
        SELECT b.*, a.user_id AS beneficiary_user_id
        FROM beneficiaries b
        LEFT JOIN accounts a ON a.account_number = b.beneficiary_account_number
        WHERE b.user_id = ?
        ORDER BY b.created_at DESC, b.id DESC
        """,
        (user_id,),
    )


def get_beneficiary_for_user(user_id, beneficiary_id):
    return query_one(
        "SELECT * FROM beneficiaries WHERE id = ? AND user_id = ?",
        (beneficiary_id, user_id),
    )


def add_beneficiary(user_id, name, account_number):
    return execute(
        """
        INSERT INTO beneficiaries (user_id, beneficiary_name, beneficiary_account_number)
        VALUES (?, ?, ?)
        """,
        (user_id, name, account_number),
    )


def remove_beneficiary(user_id, beneficiary_id):
    return execute(
        "DELETE FROM beneficiaries WHERE id = ? AND user_id = ?",
        (beneficiary_id, user_id),
    )

