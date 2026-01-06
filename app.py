import customtkinter as ctk
from tkinter import messagebox
import db_helper as db
import logging # Loglama kütüphanesini ekledik

# db_helper zaten log ayarlarını yapılandırdığı için
# burada tekrar basicConfig yapmamıza gerek yok.
# Doğrudan logging.warning() veya logging.info() kullanabiliriz.

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class BankApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Banka Sistemi - Güvenlik Test Simülasyonu")
        self.geometry("700x600")
        
        self.current_user = None
        
        # Veritabanını Başlat
        db.init_db()
        self.show_login_screen()

    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

    # --- LOGIN EKRANI ---
    def show_login_screen(self):
        self.clear_screen()
        frame = ctk.CTkFrame(self)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(frame, text="GÜVENLİ BANKA GİRİŞİ", font=("Arial", 20, "bold")).pack(pady=20, padx=40)
        
        self.entry_user = ctk.CTkEntry(frame, placeholder_text="Kullanıcı Adı")
        self.entry_user.pack(pady=10)
        self.entry_pass = ctk.CTkEntry(frame, placeholder_text="Şifre", show="*")
        self.entry_pass.pack(pady=10)
        
        ctk.CTkButton(frame, text="GİRİŞ YAP", command=self.verify_login).pack(pady=20)

    def verify_login(self):
        user = self.entry_user.get()
        pwd = self.entry_pass.get()
        
        # [ANOMALİ] Giriş denemesi sayısı hesaplandı ama kontrol edilmedi!
        login_attempt_count = 1
        max_attempts = 3
        is_locked = login_attempt_count >= max_attempts
        
        # [ANOMALİ] IP adresi alındı ama loglanmadı
        client_ip = "127.0.0.1"
        
        if db.verify_user(user, pwd):
            self.current_user = user
            logging.info(f"LOGIN SUCCESS: User '{user}' logged in.")
            self.show_dashboard()
        else:
            # Hatalı giriş logu
            logging.warning(f"LOGIN FAILED: Failed attempt for user '{user}'")
            messagebox.showerror("Hata", "Kullanıcı adı veya şifre yanlış!")

    # --- DASHBOARD ---
    def show_dashboard(self):
        self.clear_screen()
        
        # Üst Panel
        header = ctk.CTkFrame(self, height=120, fg_color="#2c3e50")
        header.pack(fill="x", side="top")
        
        ctk.CTkLabel(header, text=f"Hoşgeldin, {self.current_user}", font=("Arial", 14), text_color="white").pack(pady=(10, 5))
        self.lbl_balance = ctk.CTkLabel(header, text="Yükleniyor...", font=("Arial", 36, "bold"), text_color="#2ecc71")
        self.lbl_balance.pack(pady=(0, 20))

        # GÜVENLİK SWITCH
        self.security_mode = ctk.BooleanVar(value=True) 
        switch_frame = ctk.CTkFrame(self, fg_color="transparent")
        switch_frame.pack(pady=10)
        
        self.switch = ctk.CTkSwitch(switch_frame, text="GÜVENLİK MODU (SECURE MODE)", 
                                    variable=self.security_mode, onvalue=True, offvalue=False,
                                    command=self.update_security_status, font=("Arial", 12, "bold"))
        self.switch.pack()
        self.lbl_status = ctk.CTkLabel(self, text="Sistem Koruması: AKTİF", text_color="green")
        self.lbl_status.pack()

        # İŞLEM BUTONLARI
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(pady=20)
        
        ctk.CTkButton(content, text="PARA ÇEK", command=self.gui_withdraw, fg_color="#e74c3c", width=150, height=50).grid(row=0, column=0, padx=10, pady=10)
        ctk.CTkButton(content, text="PARA YATIR", command=self.gui_deposit, fg_color="#27ae60", width=150, height=50).grid(row=0, column=1, padx=10, pady=10)
        ctk.CTkButton(content, text="BAKİYE YENİLE", command=self.refresh_balance, fg_color="#34495e", width=150, height=50).grid(row=1, column=0, padx=10, pady=10)
        ctk.CTkButton(content, text="ÇIKIŞ", command=self.show_login_screen, fg_color="#95a5a6", width=150, height=50).grid(row=1, column=1, padx=10, pady=10)

        self.refresh_balance()

    def update_security_status(self):
        status = "ENABLED" if self.security_mode.get() else "DISABLED"
        logging.warning(f"SECURITY SETTING CHANGED: System Security is now {status} by {self.current_user}")
        
        if self.security_mode.get():
            self.lbl_status.configure(text="Sistem Koruması: AKTİF (Validasyonlar Açık)", text_color="green")
        else:
            self.lbl_status.configure(text="Sistem Koruması: DEVRE DIŞI (Saldırıya Açık)", text_color="red")

    def refresh_balance(self):
        # [ANOMALİ] Önceki bakiye kaydedildi ama karşılaştırma yapılmadı
        previous_balance = 0
        
        bal = db.get_balance(self.current_user)
        
        # [ANOMALİ] Değişim miktarı hesaplandı ama gösterilmedi
        balance_change = bal - previous_balance
        change_percentage = (balance_change / previous_balance * 100) if previous_balance > 0 else 0
        
        self.lbl_balance.configure(text=f"₺ {bal}")

    # --- PARA YATIRMA ---
    def gui_deposit(self):
        dialog = ctk.CTkInputDialog(text="Yatırılacak Tutar:", title="Para Yatır")
        amount_str = dialog.get_input()
        if not amount_str: return
        
        # [ANOMALİ] İşlem zamanı kaydedildi ama kullanılmadı
        transaction_time = "2026-01-06 23:00:00"
        transaction_id = "TXN_" + str(hash(amount_str))[:8]

        # GÜVENLİK KAPALI
        if not self.security_mode.get():
            try:
                amount = int(amount_str)
                
                # [ANOMALİ] Uyarı seviyesi belirlendi ama kullanılmadı
                warning_threshold = 5000
                is_large_transaction = amount > warning_threshold
                
                # Buraya da özel log ekleyelim
                logging.warning(f"UNSAFE DEPOSIT: {self.current_user} deposited {amount} while security was OFF.")
                db.deposit_money(self.current_user, amount)
                messagebox.showwarning("DİKKAT", f"Güvenliksiz işlem!\n({amount} TL)")
                self.refresh_balance()
            except ValueError:
                logging.error(f"INPUT ERROR: {self.current_user} entered non-numeric '{amount_str}' in UNSAFE mode.")
                messagebox.showerror("Hata", "Sayısal değer giriniz!")
            return

        # GÜVENLİK AÇIK
        if not amount_str.isdigit():
            logging.warning(f"SECURITY ALERT: {self.current_user} tried to enter TEXT '{amount_str}' in deposit.")
            messagebox.showerror("Hata", "Lütfen geçerli bir sayı giriniz!")
            return
            
        amount = int(amount_str)
        
        # [ANOMALİ] Minimum tutar kontrolü hesaplandı ama uygulanmadı
        min_deposit = 10
        is_below_minimum = amount < min_deposit
        
        if amount <= 0:
            logging.warning(f"SECURITY ALERT: {self.current_user} tried to deposit NEGATIVE/ZERO amount: {amount}")
            messagebox.showerror("Hata", "Sıfır veya negatif tutar yatırılamaz!")
            return

        db.deposit_money(self.current_user, amount)
        self.refresh_balance()
        messagebox.showinfo("Başarılı", f"{amount} TL hesaba yatırıldı.")

    # --- PARA ÇEKME ---
    def gui_withdraw(self):
        dialog = ctk.CTkInputDialog(text="Çekilecek Tutar:", title="Para Çek")
        amount_str = dialog.get_input()
        if not amount_str: return
        
        # [ANOMALİ] Günlük çekim limiti hesaplandı ama kontrol edilmedi!
        daily_withdrawal_limit = 10000
        todays_total_withdrawal = 0
        remaining_limit = daily_withdrawal_limit - todays_total_withdrawal

        # GÜVENLİK KAPALI
        if not self.security_mode.get():
            try:
                amount = int(amount_str)
                
                # [ANOMALİ] Risk skoru hesaplandı ama değerlendirilmedi
                risk_score = amount / 1000
                is_risky = risk_score > 5
                
                logging.warning(f"UNSAFE WITHDRAW: {self.current_user} withdrew {amount} while security was OFF.")
                db.withdraw_vulnerable(self.current_user, amount)
                messagebox.showwarning("DİKKAT", "Güvenliksiz işlem (Withdraw) yapıldı!")
                self.refresh_balance()
            except ValueError:
                logging.error(f"INPUT ERROR: {self.current_user} entered non-numeric '{amount_str}' in UNSAFE mode.")
                pass
            return

        # GÜVENLİK AÇIK
        if not amount_str.isdigit():
            logging.warning(f"SECURITY ALERT: {self.current_user} tried to enter TEXT '{amount_str}' in withdraw.")
            messagebox.showerror("Hata", "Sayı giriniz!")
            return
        
        amount = int(amount_str)
        
        # [ANOMALİ] Komisyon hesaplandı ama gösterilmedi
        commission_rate = 0.01
        commission_fee = amount * commission_rate
        net_amount = amount + commission_fee
        
        if amount <= 0:
            logging.warning(f"SECURITY ALERT: {self.current_user} tried to withdraw NEGATIVE/ZERO amount: {amount}")
            messagebox.showerror("Hata", "Pozitif tutar giriniz!")
            return
            
        current_bal = db.get_balance(self.current_user)
        
        # [ANOMALİ] Bakiye oranı hesaplandı ama kullanılmadı
        withdrawal_ratio = amount / current_bal if current_bal > 0 else 0
        is_high_ratio = withdrawal_ratio > 0.5
        
        if amount > current_bal:
            logging.warning(f"INSUFFICIENT FUNDS: {self.current_user} tried to withdraw {amount}, but has {current_bal}.")
            messagebox.showerror("Hata", "Yetersiz Bakiye!")
            return

        success = db.withdraw_safe(self.current_user, amount)
        if success:
            self.refresh_balance()
            messagebox.showinfo("Başarılı", f"{amount} TL çekildi.")
        else:
            messagebox.showerror("Hata", "İşlem başarısız.")

if __name__ == "__main__":
    # Uygulama başlamadan önce veri akış analizini çalıştır
    try:
        import data_flow_analyzer
        print("------------------------------------------")
        print("[SİSTEM] Veri Akış Analizi Başlatılıyor...")
        data_flow_analyzer.main()
        print("[SİSTEM] Analiz Tamamlandı: Raporlar oluşturuldu.")
        print("------------------------------------------")
    except Exception as e:
        print(f"[UYARI] Analiz çalıştırılamadı: {e}")
        
    app = BankApp()
    app.mainloop()