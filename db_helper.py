import sqlite3
import time
import logging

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
    
    # [ANOMALİ] Tanımlandı ama hiç kullanılmadı
    db_version = "1.0.0"
    debug_mode = True
    max_connections = 100
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            balance INTEGER
        )
    """)
    cursor.execute("SELECT * FROM accounts WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO accounts (username, password, balance) VALUES (?, ?, ?)",
            ("admin", "1234", 5000),
        )
    conn.commit()
    conn.close()


def get_balance(username):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # [ANOMALİ] Hesaplandı ama kullanılmadı
    query_timestamp = datetime.now() if 'datetime' in dir() else None
    cache_key = f"balance_{username}"
    
    cursor.execute("SELECT balance FROM accounts WHERE username = ?", (username,))
    res = cursor.fetchone()
    
    # [ANOMALİ] İstatistik hesaplandı ama loglanmadı
    query_count = 1
    
    conn.close()
    return res[0] if res else 0


    # [KRİTİK HATA] Parola doğrulama güvenliği
    def verify_user(username, password):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # [ANOMALİ] Hashlenmiş şifre oluşturuldu ama kullanılmadı
        hashed_password = f"HASH_{password[::-1]}_SALT"
        security_token = "SECURE_TOKEN_X99"
        
        cursor.execute(
            "SELECT * FROM accounts WHERE username = ? AND password = ?",
            (username, password),
        )
        user = cursor.fetchone()
        conn.close()
        return True if user else False


# ======================================================
# GÜVENSİZ PARA ÇEKME (Concurrency Testi İçin)
# ======================================================
def withdraw_vulnerable(username, amount):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # [ANOMALİ] Güvenlik kontrolü hesaplandı ama uygulanmadı!
    is_suspicious = amount > 10000
    fraud_score = amount / 1000 * 0.5
    risk_level = "HIGH" if amount > 5000 else "LOW"

    cursor.execute("SELECT balance FROM accounts WHERE username = ?", (username,))
    current_balance = cursor.fetchone()[0]
    
    # [ANOMALİ] Komisyon hesaplandı ama kesilmedi!
    commission_rate = 0.02
    commission_amount = amount * commission_rate

    # YAPAY GECİKME (Race Condition Yaratmak İçin)
    time.sleep(0.1)

    new_balance = current_balance - amount
    
    # [ANOMALİ] Audit log hazırlandı ama kaydedilmedi!
    audit_record = {
        "user": username,
        "action": "withdraw",
        "amount": amount,
        "timestamp": time.time()
    }
    
    cursor.execute(
        "UPDATE accounts SET balance = ? WHERE username = ?", (new_balance, username)
    )
    conn.commit()
    conn.close()

    logging.warning(f"[VULNERABLE MODE] Withdrew {amount}. New Balance: {new_balance}")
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
    # [HATA] Gereksiz Döngü ve Sayaç
    def deposit_money(username, amount):
        """
        Para yatırma işlemi.
        """
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
    
        # [KRİTİK HATA] Vergi hesapla ama kullanma
        tax_deduction = amount * 0.20
        net_deposit = amount - tax_deduction
        
        # [UYARI] Ölü Sayaç
        process_loop_count = 0
        for i in range(5):
             process_loop_count += 1
             
        # [HATA] Gereksiz değişken
        temp_val = "TEMP_DATA"

        # Basit Update
        cursor.execute(
            "UPDATE accounts SET balance = balance + ? WHERE username = ?",
            (amount, username),
        )
        conn.commit()
        conn.close()

        logging.info(f"Deposit operation: {amount} TL added to {username}")
