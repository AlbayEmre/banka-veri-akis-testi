import sqlite3
import time
import logging
import os

# Log Ayarları
logging.basicConfig(
    filename="system_audit.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

DB_NAME = "banka.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            balance INTEGER
        )
    """)

    # Transaction History Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            transaction_type TEXT,
            amount INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SELECT * FROM accounts WHERE username = 'admin'")
    if not cursor.fetchone():
        admin_password = os.environ.get('ADMIN_PASSWORD', '1234')
        cursor.execute(
            "INSERT INTO accounts (username, password, balance) VALUES (?, ?, ?)",
            ("admin", admin_password, 5000),
        )
    conn.commit()
    conn.close()


def get_balance(username):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM accounts WHERE username = ?", (username,))
    res = cursor.fetchone()
    conn.close()
    return res[0] if res else 0


def verify_user(username, password):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM accounts WHERE username = ? AND password = ?",
            (username, password),
        )
        user = cursor.fetchone()
        conn.close()
        return True if user else False
    except Exception as e:
        logging.error(f"DB Error in verify_user: {e}")
        return False


def log_transaction(username, transaction_type, amount):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transactions (username, transaction_type, amount) VALUES (?, ?, ?)",
            (username, transaction_type, amount)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logging.error(f"DB Error in log_transaction: {e}")


def get_transactions(username):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT transaction_type, amount, timestamp FROM transactions WHERE username = ? ORDER BY timestamp DESC",
            (username,)
        )
        transactions = cursor.fetchall()
        conn.close()
        return transactions
    except Exception as e:
        logging.error(f"DB Error in get_transactions: {e}")
        return []


# ======================================================
# GÜVENSİZ PARA ÇEKME (Concurrency Testi İçin)
# ======================================================
def withdraw_vulnerable(username, amount):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT balance FROM accounts WHERE username = ?", (username,))
    current_balance = cursor.fetchone()[0]

    # YAPAY GECİKME (Race Condition Yaratmak İçin)
    time.sleep(0.1)

    new_balance = current_balance - amount
    cursor.execute(
        "UPDATE accounts SET balance = ? WHERE username = ?", (new_balance, username)
    )
    conn.commit()
    conn.close()

    logging.warning(f"[VULNERABLE MODE] Withdrew {amount}. New Balance: {new_balance}")

    # Log transaction
    log_transaction(username, "WITHDRAW (Vulnerable)", amount)

    return True


# ======================================================
# GÜVENLİ PARA ÇEKME
# ======================================================
def withdraw_safe(username, amount):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE accounts 
            SET balance = balance - ? 
            WHERE username = ? AND balance >= ?
        """,
            (amount, username, amount),
        )

        if cursor.rowcount > 0:
            conn.commit()
            logging.info(f"[SECURE MODE] Successfully withdrew {amount}.")

            # Log transaction
            log_transaction(username, "WITHDRAW", amount)

            return True
        else:
            logging.error("[SECURE MODE] Failed: Insufficient funds.")
            return False
    except Exception as e:
        logging.error(f"DB Error: {e}")
        return False
    finally:
        conn.close()


# ======================================================
# YENİ EKLENEN: PARA YATIRMA (Ortak Fonksiyon)
# ======================================================
def deposit_money(username, amount):
    """
    Para yatırma işlemi.
    Not: Buradaki güvenlik açığı DB katmanında değil,
    UI katmanında (app.py) negatif sayı gönderilmesiyle oluşur.
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Basit Update
        cursor.execute(
            "UPDATE accounts SET balance = balance + ? WHERE username = ?",
            (amount, username),
        )
        conn.commit()
        conn.close()

        # Log transaction
        log_transaction(username, "DEPOSIT", amount)

        logging.info(f"Deposit operation: {amount} TL added to {username}")
    except Exception as e:
        logging.error(f"DB Error in deposit_money: {e}")
