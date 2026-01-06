import customtkinter as ctk
from tkinter import messagebox
import db_helper as db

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

        ctk.CTkLabel(
            frame, text="GÜVENLİ BANKA GİRİŞİ", font=("Arial", 20, "bold")
        ).pack(pady=20, padx=40)

        self.entry_user = ctk.CTkEntry(frame, placeholder_text="Kullanıcı Adı")
        self.entry_user.pack(pady=10)
        self.entry_pass = ctk.CTkEntry(frame, placeholder_text="Şifre", show="*")
        self.entry_pass.pack(pady=10)

        ctk.CTkButton(frame, text="GİRİŞ YAP", command=self.verify_login).pack(pady=20)

    def verify_login(self):
        user = self.entry_user.get()
        pwd = self.entry_pass.get()
        if db.verify_user(user, pwd):
            self.current_user = user
            self.show_dashboard()
        else:
            messagebox.showerror("Hata", "Kullanıcı adı veya şifre yanlış!")

    # --- DASHBOARD ---
    def show_dashboard(self):
        self.clear_screen()

        # Üst Panel
        header = ctk.CTkFrame(self, height=120, fg_color="#2c3e50")
        header.pack(fill="x", side="top")

        ctk.CTkLabel(
            header,
            text=f"Hoşgeldin, {self.current_user}",
            font=("Arial", 14),
            text_color="white",
        ).pack(pady=(10, 5))
        self.lbl_balance = ctk.CTkLabel(
            header,
            text="Yükleniyor...",
            font=("Arial", 36, "bold"),
            text_color="#2ecc71",
        )
        self.lbl_balance.pack(pady=(0, 20))

        # GÜVENLİK SWITCH
        self.security_mode = ctk.BooleanVar(value=True)
        switch_frame = ctk.CTkFrame(self, fg_color="transparent")
        switch_frame.pack(pady=10)

        self.switch = ctk.CTkSwitch(
            switch_frame,
            text="GÜVENLİK MODU (SECURE MODE)",
            variable=self.security_mode,
            onvalue=True,
            offvalue=False,
            command=self.update_security_status,
            font=("Arial", 12, "bold"),
        )
        self.switch.pack()
        self.lbl_status = ctk.CTkLabel(
            self, text="Sistem Koruması: AKTİF", text_color="green"
        )
        self.lbl_status.pack()

        # İŞLEM BUTONLARI
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(pady=20)

        # Grid Yapısı: [Para Çek] [Para Yatır]
        #              [Yenile]   [Çıkış]

        ctk.CTkButton(
            content,
            text="PARA ÇEK",
            command=self.gui_withdraw,
            fg_color="#e74c3c",
            width=150,
            height=50,
        ).grid(row=0, column=0, padx=10, pady=10)

        # --- YENİ EKLENEN BUTON ---
        ctk.CTkButton(
            content,
            text="PARA YATIR",
            command=self.gui_deposit,
            fg_color="#27ae60",
            width=150,
            height=50,
        ).grid(row=0, column=1, padx=10, pady=10)
        # --------------------------

        ctk.CTkButton(
            content,
            text="BAKİYE YENİLE",
            command=self.refresh_balance,
            fg_color="#34495e",
            width=150,
            height=50,
        ).grid(row=1, column=0, padx=10, pady=10)
        ctk.CTkButton(
            content,
            text="ÇIKIŞ",
            command=self.show_login_screen,
            fg_color="#95a5a6",
            width=150,
            height=50,
        ).grid(row=1, column=1, padx=10, pady=10)

        self.refresh_balance()

    def update_security_status(self):
        if self.security_mode.get():
            self.lbl_status.configure(
                text="Sistem Koruması: AKTİF (Validasyonlar Açık)", text_color="green"
            )
        else:
            self.lbl_status.configure(
                text="Sistem Koruması: DEVRE DIŞI (Saldırıya Açık)", text_color="red"
            )

    def refresh_balance(self):
        bal = db.get_balance(self.current_user)
        self.lbl_balance.configure(text=f"₺ {bal}")

    # --- PARA YATIRMA FONKSİYONU ---
    def gui_deposit(self):
        dialog = ctk.CTkInputDialog(text="Yatırılacak Tutar:", title="Para Yatır")
        amount_str = dialog.get_input()
        if not amount_str:
            return

        # SENARYO 1: GÜVENLİK KAPALI (NEGATİF TEST)
        if not self.security_mode.get():
            try:
                # DİKKAT: Negatif kontrolü yapmıyoruz!
                # Kullanıcı -500 girerse hesap -500 TL azalır.
                amount = int(amount_str)
                db.deposit_money(self.current_user, amount)
                messagebox.showwarning(
                    "DİKKAT", f"Güvenliksiz yatırma işlemi yapıldı!\n({amount} TL)"
                )
                self.refresh_balance()
            except ValueError:
                messagebox.showerror("Hata", "Sayısal değer giriniz!")
            return

        # SENARYO 2: GÜVENLİK AÇIK (POZİTİF TEST)
        if not amount_str.isdigit():
            messagebox.showerror("Hata", "Lütfen geçerli bir sayı giriniz!")
            return

        amount = int(amount_str)
        if amount <= 0:
            messagebox.showerror("Hata", "Sıfır veya negatif tutar yatırılamaz!")
            return

        db.deposit_money(self.current_user, amount)
        self.refresh_balance()
        messagebox.showinfo("Başarılı", f"{amount} TL hesaba yatırıldı.")

    # --- PARA ÇEKME FONKSİYONU ---
    def gui_withdraw(self):
        dialog = ctk.CTkInputDialog(text="Çekilecek Tutar:", title="Para Çek")
        amount_str = dialog.get_input()
        if not amount_str:
            return

        if not self.security_mode.get():
            try:
                amount = int(amount_str)
                db.withdraw_vulnerable(self.current_user, amount)
                messagebox.showwarning(
                    "DİKKAT", "Güvenliksiz işlem (Withdraw) yapıldı!"
                )
                self.refresh_balance()
            except ValueError:
                pass
            return

        if not amount_str.isdigit():
            messagebox.showerror("Hata", "Sayı giriniz!")
            return

        amount = int(amount_str)
        if amount <= 0:
            messagebox.showerror("Hata", "Pozitif tutar giriniz!")
            return

        current_bal = db.get_balance(self.current_user)
        if amount > current_bal:
            messagebox.showerror("Hata", "Yetersiz Bakiye!")
            return

        success = db.withdraw_safe(self.current_user, amount)
        if success:
            self.refresh_balance()
            messagebox.showinfo("Başarılı", f"{amount} TL çekildi.")
        else:
            messagebox.showerror("Hata", "İşlem başarısız.")


if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
