# 🏦 Güvenli Banka Sistemi Simülasyonu (Security & Concurrency Testing)

Bu proje, bir bankacılık uygulaması üzerinden **Yazılım Güvenliği**, **Race Condition (Yarış Durumu)** ve **Veritabanı Bütünlüğü** kavramlarını simüle etmek amacıyla geliştirilmiştir.

Uygulama, "Güvenli Mod" ve "Güvensiz Mod" arasında geçiş yapabilen bir yapıya sahiptir. Bu sayede güvenlik açıklarının (örn: Negatif para yatırma, Eşzamanlılık saldırıları) sonuçları canlı olarak gözlemlenebilir.

---

## 🚀 Kurulum ve Çalıştırma

Projeyi bilgisayarınıza indirdikten sonra aşağıdaki adımları takip ederek 1 dakika içinde çalışır hale getirebilirsiniz.

### 1. Projeyi Klonlayın
```
git clone https://github.com/devOzdemir/banka-veri-akis-testi.git
cd <PROJE_KLASORU>
```

## 2. Sanal Ortam Kur

```
# Windows
python -m venv .venv
.\.venv\Scripts\activate

# Mac/Linux
python3 -m venv .venv
source venv/bin/activate
```

## 3. Kütüphaneleri Yükle:

```
pip install -r requirements.txt
```

## 4. Uygulamayı Başlatın 

```
python app.py
```

- Kullanıcı adı : `admin`
- Sifre : `1234`

## 🧪 Test Senaryoları Nasıl Uygulanır?

## Senaryo 1: Eşzamanlılık Saldırısı (Concurrency Attack)

Sistemin veritabanı kilidi (Lock) olmadan çoklu isteklere nasıl yanıt verdiğini test etmek için:

1) `app.py` çalışırken yeni bir terminal açın.

2) Aşağıdaki komutu çalıştırın:

```
python test_concurrency.py
```
3) Script, sisteme aynı anda 20+ işlem gönderecek ve sonucu raporlayacaktır.  
4) Ana ekranda **"BAKİYE YENİLE"** butonuna basarak bakiyedeki tutarsızlığı gözlemleyebilirsiniz.


## Senaryo 2: Negatif Testler

Uygulama içindeki **"GÜVENLİK MODU"** anahtarını **KAPALI** konuma getirerek şunları deneyebilirsiniz:

- Negatif tutar ile çekme / yatırma  
- Harf veya geçersiz karakter girişi  
- Limit aşımı kontrollerinin devre dışı kalması  


## ⚠️ Önemli Not: Veritabanı ve Log Dosyaları Hakkında

Projeyi indirdiğinizde klasörde `banka.db` veya `.log` dosyalarını göremeyebilirsiniz. Bu bir hata değildir.

Bu proje **"Self-Healing" (Kendi Kendini Onaran)** bir yapıya sahiptir:

- **Veritabanı (`banka.db`)**: Uygulama (`app.py`) ilk kez çalıştırıldığında `db_helper.py` modülü veritabanını ve admin kullanıcısını otomatik olarak sıfırdan oluşturur.
- **Sistem Logları (`system_audit.log`)**: Para çekme/yatırma gibi işlem yapmaya başladığınızda sistem bu dosyayı otomatik oluşturur ve loglamayı başlatır.
- **Test Raporu (`concurrency_report.txt`)**: Saldırı testi (`test_concurrency.py`) çalıştırıldığında analiz sonuçlarını içeren rapor dosyası otomatik üretilir.

Bu dosyalar `/.gitignore` ile repoya dahil edilmemiştir. Amaç, her kullanıcının kendi yerel ortamında temiz bir başlangıç yapabilmesidir.


## 📊 Veri Akış Analizi (Data Flow Analysis)

Bu proje, kendi kaynak kodunu **otomatik olarak analiz eden** ve olası güvenlik/performans hatalarını raporlayan bir sisteme sahiptir.

### 🚀 Nasıl Çalışır?
Uygulama her başlatıldığında (`app.py`), arka planda analiz motoru çalışır ve aşağıdaki raporları oluşturur:

1.  **data_flow.json**: Yazılımın tüm giriş/çıkış ve işlem değişkenlerinin teknik detaylarını içeren JSON dosyası.
2.  **FINAL_REPORT.txt**: İnsan tarafından okunabilir, detaylı hata raporu.

### ⚠️ Raporlanan Hata Türleri
Analizör, kod içerisindeki **anomalileri** tespit eder ve şu etiketlerle raporlar:
- **[KRİTİK HATA]**: Hesaplanan ancak kullanılmayan güvenlik (şifre, token) veya finansal (vergi, komisyon) verileri.
- **[HATA]**: Gereksiz yere tanımlanmış ve sistem kaynağı tüketen değişkenler.
- **[UYARI]**: Kod içerisinde çalışan ama hiçbir şeye etki etmeyen "Ölü Kod" (Dead Code) parçacıkları.

## 📂 Proje Yapısı

- `app.py`: Ana uygulama ve grafik arayüz (GUI)
- `db_helper.py`: Veritabanı bağlantıları ve iş mantığı (Back-end)
- `test_concurrency.py`: Otomatik saldırı ve stres testi scripti
- `requirements.txt`: Proje bağımlılıkları