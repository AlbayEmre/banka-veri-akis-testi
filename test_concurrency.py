import threading
import db_helper as db
import time
import datetime

# ========================================================
# CONCURRENCY ATTACK SIMULATION & REPORTING
# ========================================================

USERNAME = "admin"
ATTACK_COUNT = 20  # 20 kişi saldırıyor
AMOUNT = 50  # Her biri 50 TL
# Beklenen Toplam Kayıp: 1000 TL


def attack_wallet(thread_id):
    # Saldırganlar sisteme yükleniyor
    db.withdraw_vulnerable(USERNAME, AMOUNT)
    # Ekrana bilgi bas (opsiyonel)
    # print(f"[Thread-{thread_id}] İstek gönderildi.")


def run_test():
    print(f"--- SALDIRI BAŞLIYOR: {ATTACK_COUNT} Kullanıcı x {AMOUNT} TL ---")

    # 1. Başlangıç Bakiyesini Al
    initial_balance = db.get_balance(USERNAME)

    start_time = time.time()

    # 2. Saldırıyı Başlat
    threads = []
    for i in range(ATTACK_COUNT):
        t = threading.Thread(target=attack_wallet, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    end_time = time.time()

    # 3. Sonuçları Analiz Et
    final_balance = db.get_balance(USERNAME)
    total_withdrawn = initial_balance - final_balance
    expected_withdrawn = ATTACK_COUNT * AMOUNT
    expected_balance = initial_balance - expected_withdrawn

    duration = end_time - start_time

    # 4. Rapor Metnini Hazırla
    report_content = f"""
    ========================================
    GÜVENLİK TESTİ SONUÇ RAPORU (CONCURRENCY)
    Tarih: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    ========================================
    
    TEST PARAMETRELERİ:
    -------------------
    Hedef Kullanıcı : {USERNAME}
    Saldırı Sayısı  : {ATTACK_COUNT} thread
    İşlem Başı Tutar: {AMOUNT} TL
    Test Süresi     : {duration:.4f} saniye
    
    FİNANSAL ANALİZ:
    ----------------
    Başlangıç Bakiyesi : {initial_balance} TL
    Olması Gereken     : {expected_balance} TL
    Gerçekleşen Bakiye : {final_balance} TL
    
    SONUÇ:
    ------
    """

    if final_balance != expected_balance:
        difference = final_balance - expected_balance
        report_content += f"[KRİTİK HATA] RACE CONDITION TESPİT EDİLDİ!\n"
        report_content += f"Banka Zararı (Kaybolan İşlem): {difference} TL\n"
        report_content += f"Sistem {expected_withdrawn} TL düşmesi gerekirken sadece {total_withdrawn} TL düştü.\n"
        status_msg = ">>> TEST TAMAMLANDI: AÇIK BULUNDU (Rapor kaydedildi)"
    else:
        report_content += "[BAŞARILI] Herhangi bir tutarsızlık görülmedi.\n"
        status_msg = ">>> TEST TAMAMLANDI: SİSTEM GÜVENLİ GÖRÜNÜYOR"

    report_content += "\n========================================"

    # 5. Raporu Dosyaya Yaz
    with open("concurrency_report.txt", "w", encoding="utf-8") as f:
        f.write(report_content)

    # 6. Ekrana da özet geç
    print(report_content)
    print(status_msg)


if __name__ == "__main__":
    run_test()
