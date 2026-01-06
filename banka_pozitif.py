# ==================================
# DUZELTILMIS BANKA SISTEMI
# POZITIF + NEGATIF + BRUTE FORCE
# ==================================

KULLANICI_ADI = "admin"
sifre = "1234"
bakiye = 2000
GUNLUK_LIMIT = 5000

# Brute force ayarlari
MAX_DENEME = 3
deneme_sayisi = 0
hesap_kilitli = False


def giris():
    global deneme_sayisi, hesap_kilitli

    if hesap_kilitli:
        print("HATA: Hesap gecici olarak kilitlidir")
        return False

    ka = input("Kullanici adi: ")
    sf = input("Sifre: ")

    if ka != KULLANICI_ADI or sf != sifre:
        deneme_sayisi += 1
        print("HATA: Kullanici adi veya sifre hatali")

        if deneme_sayisi >= MAX_DENEME:
            hesap_kilitli = True
            print("HATA: Cok fazla hatali deneme. Hesap kilitlendi")

        return False

    # Basarili giris
    deneme_sayisi = 0
    return True


def para_cek():
    global bakiye
    tutar = input("Cekilecek tutar: ")

    if not tutar.isdigit():
        print("HATA: Sayisal deger giriniz")
        return

    tutar = int(tutar)

    if tutar <= 0:
        print("HATA: Gecersiz tutar")
        return

    if tutar > GUNLUK_LIMIT:
        print("HATA: Gunluk limit asildi")
        return

    if tutar > bakiye:
        print("HATA: Yetersiz bakiye")
        return

    bakiye -= tutar
    print("Islem basarili. Yeni bakiye:", bakiye)


def para_yatir():
    global bakiye
    tutar = input("Yatirilacak tutar: ")

    if not tutar.isdigit():
        print("HATA: Sayisal deger giriniz")
        return

    tutar = int(tutar)

    if tutar <= 0:
        print("HATA: Gecersiz tutar")
        return

    bakiye += tutar
    print("Para yatirma basarili. Yeni bakiye:", bakiye)


def sifre_degistir():
    global sifre
    eski = input("Eski sifre: ")

    if eski != sifre:
        print("HATA: Eski sifre yanlis")
        return

    yeni = input("Yeni sifre: ")

    if len(yeni) < 4:
        print("HATA: Sifre en az 4 haneli olmali")
        return

    sifre = yeni
    print("Sifre basariyla degistirildi")


# =========================
# ANA MENU
# =========================

print("BANKA SISTEMI (DUZELTILMIS + GUVENLIKLI)")

if giris():
    while True:
        print("\n1- Para Cek")
        print("2- Para Yatir")
        print("3- Sifre Degistir")
        print("4- Cikis")

        secim = input("Secim: ")

        if secim == "1":
            para_cek()
        elif secim == "2":
            para_yatir()
        elif secim == "3":
            sifre_degistir()
        elif secim == "4":
            print("Cikis yapildi")
            break
        else:
            print("HATA: Gecersiz secim")
else:
    print("Giris reddedildi")
