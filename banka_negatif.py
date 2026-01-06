# ==================================
# HATALI BANKA SISTEMI 
# (NEGATIF TEST)
# ==================================

kullanici_adi = "admin"
sifre = "1234"
bakiye = 5000


#GİRİŞ
def giris():
    ka = input("Kullanici adi: ")
    sf = input("Sifre: ")
    return ka == kullanici_adi and sf == sifre


#PARA ÇEKME
def para_cek():
    global bakiye
    tutar = int(input("Cekilecek tutar: "))  # HATA: kontrol yok
    bakiye -= tutar
    print("Yeni bakiye:", bakiye)


#PARA YATIRMA
def para_yatir():
    global bakiye
    tutar = int(input("Yatirilacak tutar: "))  # HATA
    bakiye += tutar
    print("Yeni bakiye:", bakiye)


#ŞİFRE DEĞİŞME
def sifre_degistir():
    global sifre
    sifre = input("Yeni sifre: ")  # HATA: kontrol yok
    print("Sifre degistirildi")


print("BANKA SISTEMI (HATALI)")

if giris():
    print("Giris basarili")
    para_cek()
    para_yatir()
    sifre_degistir()
else:
    print("Giris basarisiz")
