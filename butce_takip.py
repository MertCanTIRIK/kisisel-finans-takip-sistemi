import tkinter as tk  # Görsel pencere için gerekli 
from tkinter import messagebox  # Uyarı kutusu için gerekli
import sqlite3  # Bilgileri saklamak için gerekli
import sys  # Programı kapatmak için gerekli
import hashlib  # Şifreleri güvenli saklamak için gerekli
import hmac  # Şifreleri güvenli karşılaştırmak için gerekli
import os  # Rastgele tuz üretmek için gerekli

SIFRE_TEKRAR = 200_000  # Şifre özetinin kaç kez hesaplanacağı (yükseldikçe kırmak zorlaşır)


def sifre_ozetle(sifre):  # Şifreyi geri çevrilemeyen bir özete dönüştürür
    tuz = os.urandom(16)  # Her şifre için farklı rastgele tuz
    ozet = hashlib.pbkdf2_hmac("sha256", sifre.encode("utf-8"), tuz, SIFRE_TEKRAR)
    return f"pbkdf2${SIFRE_TEKRAR}${tuz.hex()}${ozet.hex()}"


def sifre_dogru_mu(sifre, kayitli):  # Girilen şifre kayıttaki ile aynı mı kontrol eder
    if not kayitli:
        return False
    if kayitli.startswith("pbkdf2$"):  # Yeni yöntemle saklanmış şifre
        _, tekrar, tuz, ozet = kayitli.split("$")
        yeni = hashlib.pbkdf2_hmac("sha256", sifre.encode("utf-8"), bytes.fromhex(tuz), int(tekrar))
        return hmac.compare_digest(yeni.hex(), ozet)
    return hmac.compare_digest(sifre, kayitli)  # Eski sürümden kalan düz metin şifre

class ParaGirisEntry(tk.Entry):  # Para girişleri için özel yazı kutusu
    def __init__(self, master=None, **kwargs):  # Yazı kutusunu başlatır
        super().__init__(master, **kwargs)  # Üst sınıfı başlatır
        self.bind('<KeyRelease>', self.format_para)  # Tuşa basınca format_para fonksiyonunu çalıştırır

    def format_para(self, event):  # Para formatını düzenler
        if not event.char:  # Eğer tuşa basılmadıysa çıkar
            return
        if event.char.isdigit() or event.char == '\b':  # Eğer rakam veya silme tuşuysa
            deger = self.get().replace(".", "")  # Noktaları kaldırır
            if deger:  # Eğer değer varsa
                try:
                    sayi = int(deger)  # Değeri sayıya çevirir
                    formatli_deger = "{:,}".format(sayi).replace(",", ".")  # Sayıyı noktalı formata çevirir
                    self.delete(0, tk.END)  # Yazı kutusunu temizler
                    self.insert(0, formatli_deger)  # Formatlanmış sayıyı ekler
                except ValueError:  # Hata olursa
                    pass  # Hiçbir şey yapma

class ButceTakipUygulamasi:  # Ana program sınıfı
    def __init__(self):  # Programı başlatır
        self.db = sqlite3.connect("butce_takip.db")  # Veritabanına bağlanır
        self.cursor = self.db.cursor()  # Veritabanı işlemleri için cursor oluşturur
        self.veritabani_olustur()  # Veritabanı tablolarını oluşturur
        self.pencere = tk.Tk()  # Ana pencereyi oluşturur
        self.pencere.title("Bütçe Takip Uygulaması")  # Pencere başlığını ayarlar
        self.pencere.geometry("1100x700")  # Pencere boyutunu ayarlar
        self.pencere.configure(bg="#181c22")  # Pencere arka plan rengini ayarlar
        self.kullanici_bilgileri = {}  # Kullanıcı bilgilerini tutacak sözlük
        self.kategoriler = ["Gıda", "Ulaşım", "Barınma", "Eğitim", "Vergi", "Eğlence", "Faturalar", "Sağlık", "Yatırım"]  # Varsayılan kategoriler
        self.kategori_butceleri = {}  # Kategori bütçelerini tutacak sözlük
        self.isim = ""  # Kullanıcı adı
        self.soyisim = ""  # Kullanıcı soyadı
        self.kullanici_id = None  # Kullanıcı numarası
        self.ilk_isim_ekrani()  # İlk ekranı gösterir

    def veritabani_olustur(self):  # Veritabanı tablolarını oluşturur
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS kullanicilar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                isim TEXT,
                soyisim TEXT,
                sifre TEXT,
                yas INTEGER,
                maas REAL
            )
        """)  # Kullanıcılar tablosunu oluşturur
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS kategoriler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kullanici_id INTEGER,
                kategori TEXT,
                ayrilan REAL,
                harcanan REAL,
                kalan REAL,
                FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id)
            )
        """)  # Kategoriler tablosunu oluşturur
        self.db.commit()  # Değişiklikleri kaydeder

    def para_formatla(self, miktar):  # Para değerini düzenler
        try:
            miktar = int(float(miktar))  # Sayıyı tam sayıya çevirir
        except:
            miktar = 0  # Hata olursa sıfır yapar
        return "{:,}".format(miktar).replace(",", ".")  # Sayıyı noktalı formata çevirir

    def para_degerini_al(self, entry_text):  # Yazıdan para değerini alır
        try:
            return float(entry_text.replace(".", ""))  # Noktaları kaldırıp sayıya çevirir
        except ValueError:
            return 0  # Hata olursa sıfır döndürür

    def ilk_isim_ekrani(self):  # İlk ekranı açar
        for widget in self.pencere.winfo_children():
            widget.destroy()  # Önceki tüm ekran öğelerini temizler
        ana_frame = tk.Frame(self.pencere, bg="#181c22")  # Ana çerçeveyi oluşturur
        ana_frame.pack(expand=True, fill="both")  # Çerçeveyi ekrana yerleştirir
        baslik = tk.Label(ana_frame, text="Hoşgeldiniz!", font=("Segoe UI", 28, "bold"), bg="#181c22", fg="#00cec9")  # Başlık yazısını oluşturur
        baslik.pack(pady=60)  # Başlığı yerleştirir

        alt_yazi = tk.Label(ana_frame, text="Lütfen isminizi ve soyisminizi giriniz.", font=("Segoe UI", 16), bg="#181c22", fg="#f1f2f6")  # Alt yazıyı oluşturur
        alt_yazi.pack(pady=10)  # Alt yazıyı yerleştirir

        form_frame = tk.Frame(ana_frame, bg="#181c22")  # Form çerçevesini oluşturur
        form_frame.pack(pady=20)  # Form çerçevesini yerleştirir

        tk.Label(form_frame, text="İsim:", font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").grid(row=0, column=0, sticky="w", pady=5)  # İsim etiketini oluşturur
        self.ilk_isim_entry = tk.Entry(form_frame, font=("Segoe UI", 14), width=28, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb")  # İsim giriş kutusunu oluşturur
        self.ilk_isim_entry.grid(row=0, column=1, pady=5, padx=10)  # İsim giriş kutusunu yerleştirir

        tk.Label(form_frame, text="Soyisim:", font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").grid(row=1, column=0, sticky="w", pady=5)  # Soyisim etiketini oluşturur
        self.ilk_soyisim_entry = tk.Entry(form_frame, font=("Segoe UI", 14), width=28, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb")  # Soyisim giriş kutusunu oluşturur
        self.ilk_soyisim_entry.grid(row=1, column=1, pady=5, padx=10)  # Soyisim giriş kutusunu yerleştirir

        devam_btn = tk.Button(ana_frame, text="Devam", command=self.ilk_isim_kaydet,  # Devam butonunu oluşturur
                              bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 15, "bold"),
                              activebackground="#00cec9", activeforeground="#232936",
                              bd=0, relief="flat", width=20, height=2, cursor="hand2")
        devam_btn.pack(pady=30)  # Devam butonunu yerleştirir

    def ilk_isim_kaydet(self):  # İsim ve soyisim bilgilerini kaydeder
        isim = self.ilk_isim_entry.get().strip()  # İsim bilgisini alır
        soyisim = self.ilk_soyisim_entry.get().strip()  # Soyisim bilgisini alır
        if not isim or not soyisim:  # İsim veya soyisim boşsa
            messagebox.showerror("Hata", "Lütfen isim ve soyisim giriniz!")  # Hata mesajı gösterir
            return
        self.isim = isim  # İsmi kaydeder
        self.soyisim = soyisim  # Soyismi kaydeder
        self.giris_ekrani_goster()  # Giriş ekranını gösterir

    def giris_ekrani_goster(self):  # Giriş ekranını gösterir
        for widget in self.pencere.winfo_children():
            widget.destroy()  # Önceki tüm ekran öğelerini temizler
        ana_frame = tk.Frame(self.pencere, bg="#181c22")  # Ana çerçeveyi oluşturur
        ana_frame.pack(expand=True, fill="both")  # Çerçeveyi ekrana yerleştirir
        baslik = tk.Label(ana_frame, text=f"Hoşgeldin {self.isim} {self.soyisim}!", font=("Segoe UI", 28, "bold"), bg="#181c22", fg="#00cec9")  # Hoşgeldin mesajını oluşturur
        baslik.pack(pady=60)  # Başlığı yerleştirir

        alt_yazi = tk.Label(ana_frame, text="Lütfen devam etmek için bir seçim yapınız.", font=("Segoe UI", 16), bg="#181c22", fg="#f1f2f6")  # Alt yazıyı oluşturur
        alt_yazi.pack(pady=10)  # Alt yazıyı yerleştirir

        buton_frame = tk.Frame(ana_frame, bg="#181c22")  # Buton çerçevesini oluşturur
        buton_frame.pack(pady=40)  # Buton çerçevesini yerleştirir

        kaydol_btn = tk.Button(buton_frame, text="Kayıt Ol", command=self.giris_ekrani_olustur,  # Kayıt ol butonunu oluşturur
                               bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 15, "bold"),
                               activebackground="#00cec9", activeforeground="#232936",
                               bd=0, relief="flat", width=20, height=2, cursor="hand2")
        kaydol_btn.grid(row=0, column=0, padx=30)  # Kayıt ol butonunu yerleştirir

        def giris_yap():  # Giriş yap fonksiyonunu tanımlar
            self.giris_yap_ekrani()  # Giriş yap ekranını gösterir

        giris_btn = tk.Button(buton_frame, text="Giriş Yap", command=giris_yap,  # Giriş yap butonunu oluşturur
                              bg="#232936", fg="#00cec9", font=("Segoe UI", 15, "bold"),
                              activebackground="#2d9cdb", activeforeground="#f1f2f6",
                              bd=0, relief="flat", width=20, height=2, cursor="hand2")
        giris_btn.grid(row=0, column=1, padx=30)  # Giriş yap butonunu yerleştirir

    def giris_yap_ekrani(self):  # Giriş ekranını açar
        for widget in self.pencere.winfo_children():
            widget.destroy()  # Önceki tüm ekran öğelerini temizler
        ana_frame = tk.Frame(self.pencere, bg="#181c22")  # Ana çerçeveyi oluşturur
        ana_frame.pack(expand=True, fill="both")  # Çerçeveyi ekrana yerleştirir
        baslik = tk.Label(ana_frame, text="Giriş Yap", font=("Segoe UI", 28, "bold"), bg="#181c22", fg="#00cec9")  # Başlık yazısını oluşturur
        baslik.pack(pady=60)  # Başlığı yerleştirir

        form_frame = tk.Frame(ana_frame, bg="#181c22")  # Form çerçevesini oluşturur
        form_frame.pack(pady=20)  # Form çerçevesini yerleştirir

        tk.Label(form_frame, text="İsim:", font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").grid(row=0, column=0, sticky="w", pady=5)  # İsim etiketini oluşturur
        isim_entry = tk.Entry(form_frame, font=("Segoe UI", 14), width=28, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb")  # İsim giriş kutusunu oluşturur
        isim_entry.grid(row=0, column=1, pady=5, padx=10)  # İsim giriş kutusunu yerleştirir

        tk.Label(form_frame, text="Soyisim:", font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").grid(row=1, column=0, sticky="w", pady=5)  # Soyisim etiketini oluşturur
        soyisim_entry = tk.Entry(form_frame, font=("Segoe UI", 14), width=28, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb")  # Soyisim giriş kutusunu oluşturur
        soyisim_entry.grid(row=1, column=1, pady=5, padx=10)  # Soyisim giriş kutusunu yerleştirir

        tk.Label(form_frame, text="Şifre:", font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").grid(row=2, column=0, sticky="w", pady=5)  # Şifre etiketini oluşturur
        sifre_entry = tk.Entry(form_frame, font=("Segoe UI", 14), width=28, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", show="*", highlightthickness=2, highlightbackground="#2d9cdb")  # Şifre giriş kutusunu oluşturur
        sifre_entry.grid(row=2, column=1, pady=5, padx=10)  # Şifre giriş kutusunu yerleştirir

        def giris_yap():  # Giriş yapma işlemini gerçekleştirir
            isim = isim_entry.get().strip()  # İsim bilgisini alır
            soyisim = soyisim_entry.get().strip()  # Soyisim bilgisini alır
            sifre = sifre_entry.get().strip()  # Şifre bilgisini alır
            self.cursor.execute(  # Veritabanında aynı isimdeki kullanıcıları arar
                "SELECT id, yas, maas, sifre FROM kullanicilar WHERE isim=? AND soyisim=?",
                (isim, soyisim)
            )
            sonuc = None
            for satir in self.cursor.fetchall():  # Şifresi tutan kullanıcıyı bulur
                if sifre_dogru_mu(sifre, satir[3]):
                    sonuc = satir
                    break
            if sonuc and not str(sonuc[3]).startswith("pbkdf2$"):  # Eski düz metin şifreyi güvenli hale getirir
                self.cursor.execute("UPDATE kullanicilar SET sifre=? WHERE id=?", (sifre_ozetle(sifre), sonuc[0]))
                self.db.commit()
            if sonuc:  # Eğer kullanıcı bulunduysa
                self.kullanici_id = sonuc[0]  # Kullanıcı ID'sini kaydeder
                yas = sonuc[1] if sonuc[1] is not None else ""  # Yaş bilgisini alır
                maas = sonuc[2] if sonuc[2] is not None else ""  # Maaş bilgisini alır
                self.isim = isim  # İsmi kaydeder
                self.soyisim = soyisim  # Soyismi kaydeder
                self.kullanici_bilgileri = {"isim": isim, "soyisim": soyisim, "yas": yas, "maas": maas}  # Kullanıcı bilgilerini kaydeder
                messagebox.showinfo("Başarılı", f"Hoşgeldin {isim} {soyisim}!")  # Hoşgeldin mesajı gösterir
                self.kategori_ekranina_gec()  # Kategori ekranına geçer
            else:  # Kullanıcı bulunamadıysa
                messagebox.showerror("Hata", "Kullanıcı bulunamadı veya şifre yanlış!")  # Hata mesajı gösterir

        giris_btn = tk.Button(ana_frame, text="Giriş Yap", command=giris_yap,  # Giriş yap butonunu oluşturur
                              bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 15, "bold"),
                              activebackground="#00cec9", activeforeground="#232936",
                              bd=0, relief="flat", width=20, height=2, cursor="hand2")             
        giris_btn.pack(pady=30)  # Giriş yap butonunu yerleştirir

        geri_btn = tk.Button(ana_frame, text="← Geri", command=self.giris_ekrani_goster,  # Geri butonunu oluşturur
                             bg="#232936", fg="#00cec9", font=("Segoe UI", 12, "bold"),
                             activebackground="#2d9cdb", activeforeground="#f1f2f6",
                             bd=0, relief="flat", width=10, height=1, cursor="hand2")
        geri_btn.pack(pady=10)  # Geri butonunu yerleştirir

    def giris_ekrani_olustur(self):  # Kayıt ekranını açar
        for widget in self.pencere.winfo_children():
            widget.destroy()  # Önceki tüm ekran öğelerini temizler
        ana_frame = tk.Frame(self.pencere, bg="#181c22")  # Ana çerçeveyi oluşturur
        ana_frame.pack(expand=True, fill="both")  # Çerçeveyi ekrana yerleştirir
        baslik = tk.Label(ana_frame, text=f"{self.isim} {self.soyisim}, lütfen bilgilerini gir.", font=("Segoe UI", 28, "bold"), bg="#181c22", fg="#f1f2f6")  # Başlık yazısını oluşturur
        baslik.pack(pady=30)  # Başlığı yerleştirir

        form_frame = tk.Frame(ana_frame, bg="#181c22")  # Form çerçevesini oluşturur
        form_frame.pack()  # Form çerçevesini yerleştirir

        def kutu(label, entry, show=None):  # Giriş kutusu oluşturma fonksiyonu
            frame = tk.Frame(form_frame, bg="#181c22")  # Kutu çerçevesini oluşturur
            frame.pack(pady=10)  # Çerçeveyi yerleştirir
            tk.Label(frame, text=label, font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").pack(anchor="w")  # Etiketi oluşturur
            shadow = tk.Frame(frame, bg="#101217")  # Gölge çerçevesini oluşturur
            shadow.pack()  # Gölge çerçevesini yerleştirir
            e = entry(shadow, font=("Segoe UI", 14), width=28, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb", highlightcolor="#00cec9", show=show)  # Giriş kutusunu oluşturur
            e.pack(ipady=8, pady=2, padx=2)  # Giriş kutusunu yerleştirir
            return e  # Giriş kutusunu döndürür

        self.isim_giris = kutu("İsim:", tk.Entry)  # İsim giriş kutusunu oluşturur
        self.soyisim_giris = kutu("Soyisim:", tk.Entry)  # Soyisim giriş kutusunu oluşturur
        self.yas_giris = kutu("Yaş:", tk.Entry)  # Yaş giriş kutusunu oluşturur
        self.maas_giris = kutu("Maaş:", ParaGirisEntry)  # Maaş giriş kutusunu oluşturur
        self.sifre_giris = kutu("Şifre:", tk.Entry, show="*")  # Şifre giriş kutusunu oluşturur

        self.isim_giris.insert(0, self.isim)  # İsim alanını doldurur
        self.soyisim_giris.insert(0, self.soyisim)  # Soyisim alanını doldurur

        btn = tk.Button(ana_frame, text="Devam", command=self.bilgileri_kontrol_et,  # Devam butonunu oluşturur
                        bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 15, "bold"),
                        activebackground="#00cec9", activeforeground="#232936",
                        bd=0, relief="flat", width=20, height=2, cursor="hand2")
        btn.pack(pady=30)  # Devam butonunu yerleştirir

        geri_btn = tk.Button(ana_frame, text="← Geri", command=self.giris_ekrani_goster,  # Geri butonunu oluşturur
                             bg="#232936", fg="#00cec9", font=("Segoe UI", 12, "bold"),
                             activebackground="#2d9cdb", activeforeground="#f1f2f6",
                             bd=0, relief="flat", width=10, height=1, cursor="hand2")
        geri_btn.pack(pady=10)  # Geri butonunu yerleştirir

    def bilgileri_kontrol_et(self):  # Bilgileri kontrol eder ve kaydeder
        try:
            isim = self.isim_giris.get().strip()  # İsim bilgisini alır
            soyisim = self.soyisim_giris.get().strip()  # Soyisim bilgisini alır
            yas = int(self.yas_giris.get())  # Yaş bilgisini alır
            maas = self.para_degerini_al(self.maas_giris.get())  # Maaş bilgisini alır
            sifre = self.sifre_giris.get().strip()  # Şifre bilgisini alır
            if not all([isim, soyisim, sifre]):  # Gerekli alanlar boşsa
                raise ValueError("İsim, soyisim ve şifre boş bırakılamaz!")  # Hata mesajı gösterir
            self.cursor.execute("SELECT sifre FROM kullanicilar WHERE isim=? AND soyisim=?", (isim, soyisim))  # Kullanıcıyı kontrol eder
            if any(sifre_dogru_mu(sifre, satir[0]) for satir in self.cursor.fetchall()):  # Kullanıcı zaten varsa
                messagebox.showerror("Hata", "Bu kullanıcı zaten kayıtlı!")  # Hata mesajı gösterir
                return
            self.cursor.execute(  # Kullanıcıyı veritabanına ekler (şifre özet olarak saklanır)
                "INSERT INTO kullanicilar (isim, soyisim, sifre, yas, maas) VALUES (?, ?, ?, ?, ?)",
                (isim, soyisim, sifre_ozetle(sifre), yas, maas)
            )
            self.db.commit()  # Değişiklikleri kaydeder
            self.kullanici_id = self.cursor.lastrowid  # Yeni kullanıcının ID'sini kaydeder
            self.kullanici_bilgileri = {  # Kullanıcı bilgilerini kaydeder
                "isim": isim,
                "soyisim": soyisim,
                "yas": yas,
                "maas": maas
            }
            self.isim = isim  # İsmi kaydeder
            self.soyisim = soyisim  # Soyismi kaydeder
            messagebox.showinfo("Başarılı", f"Bilgileriniz başarıyla kaydedildi, {self.isim}!")  # Başarı mesajı gösterir
            self.kategori_ekranina_gec()  # Kategori ekranına geçer
        except Exception as e:  # Hata olursa
            messagebox.showerror("Hata", str(e))  # Hata mesajı gösterir

    def kategori_ekranina_gec(self):  # Kategori ekranını açar
        for widget in self.pencere.winfo_children():
            widget.destroy()  # Önceki tüm ekran öğelerini temizler
        self.pencere.configure(bg="#181c22")  # Pencere arka plan rengini ayarlar
        baslik = tk.Label(self.pencere, text=f"{self.isim}, bütçe kategorilerini doldurabilirsin.", font=("Segoe UI", 26, "bold"), bg="#181c22", fg="#f1f2f6")  # Başlık yazısını oluşturur
        baslik.pack(pady=30)  # Başlığı yerleştirir

        main_frame = tk.Frame(self.pencere, bg="#181c22")  # Ana çerçeveyi oluşturur
        main_frame.pack(expand=True, fill="both", padx=20)  # Çerçeveyi ekrana yerleştirir

        canvas = tk.Canvas(main_frame, bg="#181c22", highlightthickness=0)  # Kaydırma çubuğu için canvas oluşturur
        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)  # Kaydırma çubuğunu oluşturur
        scrollable_frame = tk.Frame(canvas, bg="#181c22")  # Kaydırılabilir çerçeveyi oluşturur

        scrollable_frame.bind(  # Kaydırma bölgesini ayarlar
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")  # Kaydırılabilir çerçeveyi canvas'a ekler
        canvas.configure(yscrollcommand=scrollbar.set)  # Kaydırma çubuğunu canvas'a bağlar

        kategori_frame = tk.Frame(scrollable_frame, bg="#181c22")  # Kategori çerçevesini oluşturur
        kategori_frame.pack(pady=20)  # Kategori çerçevesini yerleştirir

        self.cursor.execute("SELECT DISTINCT kategori FROM kategoriler WHERE kullanici_id=?", (self.kullanici_id,))  # Veritabanından kategorileri alır
        veritabani_kategorileri = [row[0] for row in self.cursor.fetchall()]  # Kategorileri listeye çevirir
        
        self.kategoriler = list(set(self.kategoriler + veritabani_kategorileri))  # Tüm kategorileri birleştirir

        row = 0  # Satır sayacı
        col = 0  # Sütun sayacı
        self.kategori_butceleri = {}  # Kategori bütçelerini tutacak sözlük
        for kategori in self.kategoriler:  # Her kategori için
            shadow = tk.Frame(kategori_frame, bg="#101217")  # Gölge çerçevesini oluşturur
            shadow.grid(row=row, column=col, padx=28, pady=23)  # Gölge çerçevesini yerleştirir
            kart = tk.Frame(shadow, bg="#232936", bd=0, relief="flat", highlightbackground="#2d9cdb", highlightthickness=2)  # Kategori kartını oluşturur
            kart.pack(padx=3, pady=3)  # Kartı yerleştirir
            btn = tk.Button(kart, text=kategori, bg="#00cec9", fg="#232936", font=("Segoe UI", 13, "bold"),  # Kategori butonunu oluşturur
                            activebackground="#2d9cdb", activeforeground="#f1f2f6",
                            bd=0, relief="flat", width=16, height=2, cursor="hand2",
                            command=lambda k=kategori: self.kategori_detay(k))
            btn.pack(pady=10, padx=10)  # Butonu yerleştirir
            kalan_butce_label = tk.Label(kart, text="", bg="#232936", fg="#8e99a8", width=20, font=("Segoe UI", 12))  # Kalan bütçe etiketini oluşturur
            kalan_butce_label.pack(pady=10)  # Etiketi yerleştirir
            self.cursor.execute("SELECT ayrilan, harcanan, kalan FROM kategoriler WHERE kullanici_id=? AND kategori=?", (self.kullanici_id, kategori))  # Kategori bütçesini alır
            sonuc = self.cursor.fetchone()  # Sonucu alır
            if sonuc:  # Eğer kategori bütçesi varsa
                ayrilan, harcanan, kalan = sonuc  # Değerleri alır
                kalan_format = self.para_formatla(kalan)  # Kalan bütçeyi formatlar
                self.kategori_butceleri[kategori] = {  # Kategori bütçesini kaydeder
                    "label": kalan_butce_label,
                    "deger": kalan,
                    "ayrilan": ayrilan,
                    "harcanan": harcanan,
                    "dolu": True
                }
                kalan_butce_label.config(  # Kalan bütçe etiketini günceller
                    text=f"Kalan: {kalan_format} TL")
            else:  # Kategori bütçesi yoksa
                self.kategori_butceleri[kategori] = {  # Boş kategori bütçesi oluşturur
                    "label": kalan_butce_label,
                    "deger": 0,
                    "ayrilan": 0,
                    "harcanan": 0,
                    "dolu": False
                }
                kalan_butce_label.config(  # Kalan bütçe etiketini günceller
                    text="Kalan: -")
            row += 1  # Satır sayacını artırır
            if row > 2:  # 3 satır dolduğunda
                row = 0  # Satır sayacını sıfırlar
                col += 1  # Sütun sayacını artırır

        kategori_ekle_btn = tk.Button(kategori_frame, text="+ Kategori Ekle",  # Kategori ekle butonunu oluşturur
                                    bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 13, "bold"),
                                    activebackground="#00cec9", activeforeground="#232936",
                                    bd=0, relief="flat", width=16, height=2, cursor="hand2",
                                    command=self.yeni_kategori_ekle)
        kategori_ekle_btn.grid(row=row, column=col, padx=28, pady=23)  # Butonu yerleştirir

        canvas.pack(side="left", fill="both", expand=True)  # Canvas'ı yerleştirir
        scrollbar.pack(side="right", fill="y")  # Kaydırma çubuğunu yerleştirir

        def _on_mousewheel(event):  # Fare tekerleği ile kaydırma fonksiyonu
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")  # Kaydırma miktarını hesaplar
        canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Fare tekerleği olayını bağlar

        buton_frame = tk.Frame(self.pencere, bg="#181c22")  # Alt buton çerçevesini oluşturur
        buton_frame.pack(side="bottom", anchor="se", padx=30, pady=30)  # Çerçeveyi yerleştirir
        rapor_buton_durumu = "normal" if any(kat["dolu"] for kat in self.kategori_butceleri.values()) else "disabled"  # Rapor butonu durumunu belirler
        self.rapor_btn = tk.Button(buton_frame, text="Sonuç Raporu", command=self.rapor_goster,  # Rapor butonunu oluşturur
                                   bg="#232936", fg="#00cec9", font=("Segoe UI", 13, "bold"),
                                   activebackground="#2d9cdb", activeforeground="#f1f2f6",
                                   bd=0, relief="flat", width=14, height=1, cursor="hand2", state=rapor_buton_durumu)
        self.rapor_btn.pack(side="left", padx=10)  # Rapor butonunu yerleştirir
        kaydet_btn = tk.Button(buton_frame, text="Kaydet", command=self.kategorileri_kaydet,  # Kaydet butonunu oluşturur
                               bg="#00cec9", fg="#232936", font=("Segoe UI", 13, "bold"),
                               activebackground="#2d9cdb", activeforeground="#f1f2f6",
                               bd=0, relief="flat", width=14, height=1, cursor="hand2")
        kaydet_btn.pack(side="left", padx=10)  # Kaydet butonunu yerleştirir
        def kategorileri_sifirla():  # Kategorileri sıfırlama fonksiyonu
            cevap = messagebox.askyesno("Sıfırla", "Tüm kategori bütçelerini ve eklenen kategorileri sıfırlamak istediğinizden emin misiniz?")  # Onay mesajı gösterir
            if cevap:  # Eğer onay verilirse
                self.cursor.execute("DELETE FROM kategoriler WHERE kullanici_id=?", (self.kullanici_id,))  # Kategorileri siler
                self.db.commit()  # Değişiklikleri kaydeder
                self.kategoriler = ["Gıda", "Ulaşım", "Barınma", "Eğitim", "Vergi", "Eğlence", "Faturalar", "Sağlık", "Yatırım"]  # Varsayılan kategorileri yükler
                for kategori, bilgiler in self.kategori_butceleri.items():  # Her kategori için
                    bilgiler["deger"] = 0  # Değerleri sıfırlar
                    bilgiler["ayrilan"] = 0
                    bilgiler["harcanan"] = 0
                    bilgiler["dolu"] = False
                    bilgiler["label"].config(text="Kalan: -")  # Etiketi günceller
                self.rapor_btn.config(state="disabled")  # Rapor butonunu devre dışı bırakır
                messagebox.showinfo("Başarılı", "Tüm kategori bütçeleri ve eklenen kategoriler sıfırlandı.")  # Başarı mesajı gösterir
                self.kategori_ekranina_gec()  # Kategori ekranını yeniler
        sifirla_btn = tk.Button(buton_frame, text="Sıfırla", command=kategorileri_sifirla,  # Sıfırla butonunu oluşturur
                                bg="#fdcb6e", fg="#232936", font=("Segoe UI", 13, "bold"),
                                activebackground="#e17055", activeforeground="#232936",
                                bd=0, relief="flat", width=14, height=1, cursor="hand2")
        sifirla_btn.pack(side="left", padx=10)  # Sıfırla butonunu yerleştirir
        cikis_btn = tk.Button(buton_frame, text="Çıkış", command=self.cikis_yap,  # Çıkış butonunu oluşturur
                              bg="#d63031", fg="#f1f2f6", font=("Segoe UI", 13, "bold"),
                              activebackground="#c0392b", activeforeground="#232936",
                              bd=0, relief="flat", width=14, height=1, cursor="hand2")
        cikis_btn.pack(side="left", padx=10)  # Çıkış butonunu yerleştirir

    def kategorileri_kaydet(self):
        try:
            toplam_butce = 0
            
            # Önce tüm kategorilerdeki değerleri topla
            for kategori in self.kategoriler:
                try:
                    miktar_text = self.kategori_butceleri[kategori].get().strip()
                    if miktar_text:  # Eğer değer girilmişse
                        miktar = self.para_degerini_al(miktar_text)
                        toplam_butce += miktar
                except:
                    continue
            
            # Maaş kontrolü
            kullanici_maas = float(self.kullanici_bilgileri["maas"])
            if toplam_butce > kullanici_maas:
                messagebox.showerror("Hata", 
                    f"Toplam bütçe ({self.para_formatla(toplam_butce)} TL) maaşınızdan ({self.para_formatla(kullanici_maas)} TL) fazla olamaz!")
                return
                
            # Kategorileri kaydet
            for kategori in self.kategoriler:
                try:
                    miktar_text = self.kategori_butceleri[kategori].get().strip()
                    if miktar_text:
                        ayrilan = self.para_degerini_al(miktar_text)
                        self.cursor.execute(
                            "INSERT OR REPLACE INTO kategoriler (kullanici_id, kategori, ayrilan, harcanan, kalan) VALUES (?, ?, ?, 0, ?)",
                            (self.kullanici_id, kategori, ayrilan, ayrilan)
                        )
                except:
                    continue
            
            self.db.commit()
            messagebox.showinfo("Başarılı", "Bütçe kategorileri güncellendi!")
            self.kategori_ekranina_gec()
            
        except Exception as e:
            messagebox.showerror("Hata", str(e))

    def cikis_yap(self):  # Programı kapatır
        cevap = messagebox.askyesno("Çıkış", "Emin misiniz? Kaydedilmemiş veriler kaybolur!")  # Onay mesajı gösterir
        if cevap:  # Eğer onay verilirse
            self.pencere.destroy()  # Pencereyi kapatır
            sys.exit()  # Programı sonlandırır

    def kategori_detay(self, kategori):  # Kategori ayrıntılarını açar
        detay_pencere = tk.Toplevel(self.pencere)  # Yeni pencere oluşturur
        detay_pencere.title(f"{self.isim} - {kategori}")  # Pencere başlığını ayarlar
        detay_pencere.geometry("400x350")  # Pencere boyutunu ayarlar
        detay_pencere.configure(bg="#181c22")  # Pencere arka plan rengini ayarlar
        tk.Label(detay_pencere, text=f"{self.isim} - {kategori}", font=("Segoe UI", 20, "bold"), bg="#181c22", fg="#f1f2f6").pack(pady=15)  # Başlık yazısını oluşturur

        def kutu(label):  # Giriş kutusu oluşturma fonksiyonu
            frame = tk.Frame(detay_pencere, bg="#181c22")  # Kutu çerçevesini oluşturur
            frame.pack(pady=8)  # Çerçeveyi yerleştirir
            tk.Label(frame, text=label, font=("Segoe UI", 12, "bold"), bg="#181c22", fg="#8e99a8").pack(anchor="w")  # Etiketi oluşturur
            shadow = tk.Frame(frame, bg="#101217")  # Gölge çerçevesini oluşturur
            shadow.pack()  # Gölge çerçevesini yerleştirir
            e = ParaGirisEntry(shadow, font=("Segoe UI", 12), width=18, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb", highlightcolor="#00cec9")  # Giriş kutusunu oluşturur
            e.pack(ipady=5, pady=2, padx=2)  # Giriş kutusunu yerleştirir
            return e  # Giriş kutusunu döndürür

        ayrilan_butce = kutu("Ayrılan Bütçe:")  # Ayrılan bütçe giriş kutusunu oluşturur
        harcanan_butce = kutu("Harcanan Bütçe:")  # Harcanan bütçe giriş kutusunu oluşturur

        kalan_butce_label = tk.Label(detay_pencere, text="Kalan Bütçe: -", bg="#181c22", font=("Segoe UI", 14, "bold"), fg="#00cec9")  # Kalan bütçe etiketini oluşturur
        kalan_butce_label.pack(pady=15)  # Etiketi yerleştirir

        def hesapla():  # Bütçe hesaplama fonksiyonu
            try:
                ayrilan = self.para_degerini_al(ayrilan_butce.get())  # Ayrılan bütçeyi alır
                harcanan = self.para_degerini_al(harcanan_butce.get())  # Harcanan bütçeyi alır
                kalan = ayrilan - harcanan  # Kalan bütçeyi hesaplar
                kalan_format = self.para_formatla(kalan)  # Kalan bütçeyi formatlar
                kalan_butce_label.config(text=f"Kalan Bütçe: {kalan_format} TL")  # Kalan bütçe etiketini günceller
                self.kategori_butceleri[kategori].update({  # Kategori bütçesini günceller
                    "deger": kalan,
                    "ayrilan": ayrilan,
                    "harcanan": harcanan,
                    "dolu": True
                })
                self.kategori_butceleri[kategori]["label"].config(  # Kategori etiketini günceller
                    text=f"Kalan: {kalan_format} TL")
                if any(kat["dolu"] for kat in self.kategori_butceleri.values()):  # Herhangi bir kategori doluysa
                    self.rapor_btn.config(state="normal")  # Rapor butonunu aktif eder
                self.cursor.execute("SELECT id FROM kategoriler WHERE kullanici_id=? AND kategori=?", (self.kullanici_id, kategori))
                sonuc = self.cursor.fetchone()
                if sonuc:
                    self.cursor.execute("UPDATE kategoriler SET ayrilan=?, harcanan=?, kalan=? WHERE id=?",
                        (ayrilan, harcanan, kalan, sonuc[0]))
                else:
                    self.cursor.execute("INSERT INTO kategoriler (kullanici_id, kategori, ayrilan, harcanan, kalan) VALUES (?, ?, ?, ?, ?)",
                        (self.kullanici_id, kategori, ayrilan, harcanan, kalan))
                self.db.commit()
                messagebox.showinfo("Başarılı", "Bilgiler başarıyla kaydedildi!")

            except ValueError:  # Sayısal değer hatası olursa
                messagebox.showerror("Hata", "Lütfen geçerli sayısal değerler girin!")  # Hata mesajı gösterir

        button_frame = tk.Frame(detay_pencere, bg="#181c22")  # Buton çerçevesini oluşturur
        button_frame.pack(pady=10)  # Çerçeveyi yerleştirir

        tk.Button(button_frame, text="Hesapla", command=hesapla,  # Hesapla butonunu oluşturur
                  bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 12, "bold"),
                  activebackground="#00cec9", activeforeground="#232936",
                  bd=0, relief="flat", width=12, height=1, cursor="hand2").pack(side="left", padx=10)  # Butonu yerleştirir

        tk.Button(button_frame, text="İptal", command=detay_pencere.destroy,  # İptal butonunu oluşturur
                  bg="#232936", fg="#00cec9", font=("Segoe UI", 12, "bold"),
                  activebackground="#2d9cdb", activeforeground="#f1f2f6",
                  bd=0, relief="flat", width=12, height=1, cursor="hand2").pack(side="left", padx=10)  # Butonu yerleştirir

    def rapor_goster(self):  # Rapor ekranını açar
        rapor_pencere = tk.Toplevel(self.pencere)  # Yeni pencere oluşturur
        rapor_pencere.title("Bütçe Raporu")  # Pencere başlığını ayarlar
        rapor_pencere.geometry("700x600")  # Pencere boyutunu ayarlar
        rapor_pencere.configure(bg="#181c22")  # Pencere arka plan rengini ayarlar

        tk.Label(rapor_pencere, text=f"{self.isim} {self.soyisim} için Bütçe Raporu", font=("Segoe UI", 24, "bold"), bg="#181c22", fg="#00cec9").pack(pady=20)  # Başlık yazısını oluşturur

        kullanici = self.kullanici_bilgileri  # Kullanıcı bilgilerini alır
        tk.Label(rapor_pencere, text=f"Kullanıcı: {kullanici['isim']} {kullanici['soyisim']}", font=("Segoe UI", 14), bg="#181c22", fg="#f1f2f6").pack()  # Kullanıcı bilgisini gösterir
        tk.Label(rapor_pencere, text=f"Yaş: {kullanici['yas']}", font=("Segoe UI", 14), bg="#181c22", fg="#f1f2f6").pack()  # Yaş bilgisini gösterir
        tk.Label(rapor_pencere, text=f"Maaş: {self.para_formatla(kullanici['maas'])} TL", font=("Segoe UI", 14), bg="#181c22", fg="#f1f2f6").pack(pady=(0, 20))  # Maaş bilgisini gösterir

        frame = tk.Frame(rapor_pencere, bg="#181c22")  # Kategori çerçevesini oluşturur
        frame.pack(pady=10)  # Çerçeveyi yerleştirir
        toplam_ayrilan = 0  # Toplam ayrılan bütçe
        toplam_harcanan = 0  # Toplam harcanan bütçe
        toplam_kalan = 0  # Toplam kalan bütçe

        self.cursor.execute("SELECT kategori, ayrilan, harcanan, kalan FROM kategoriler WHERE kullanici_id=?", (self.kullanici_id,))  # Kategori bilgilerini alır
        for kategori, ayrilan, harcanan, kalan in self.cursor.fetchall():  # Her kategori için
            ayrilan_str = self.para_formatla(ayrilan)  # Ayrılan bütçeyi formatlar
            harcanan_str = self.para_formatla(harcanan)  # Harcanan bütçeyi formatlar
            kalan_str = self.para_formatla(kalan)  # Kalan bütçeyi formatlar
            tk.Label(frame, text=f"{kategori} - Ayrılan: {ayrilan_str} TL | Harcanan: {harcanan_str} TL | Kalan: {kalan_str} TL",  # Kategori bilgilerini gösterir
                     font=("Segoe UI", 13), bg="#232936", fg="#f1f2f6", padx=10, pady=6).pack(fill="x", pady=4)
            toplam_ayrilan += ayrilan  # Toplam ayrılan bütçeyi hesaplar
            toplam_harcanan += harcanan  # Toplam harcanan bütçeyi hesaplar
            toplam_kalan += kalan  # Toplam kalan bütçeyi hesaplar

        ozet_frame = tk.Frame(rapor_pencere, bg="#232936")  # Özet çerçevesini oluşturur
        ozet_frame.pack(pady=30, fill="x", padx=30)  # Çerçeveyi yerleştirir
        tk.Label(ozet_frame, text="GENEL ÖZET", font=("Segoe UI", 16, "bold"), bg="#232936", fg="#00cec9").pack(pady=10)  # Özet başlığını oluşturur
        tk.Label(ozet_frame, text=f"Toplam Ayrılan: {self.para_formatla(toplam_ayrilan)} TL", font=("Segoe UI", 13), bg="#232936", fg="#f1f2f6").pack()  # Toplam ayrılan bütçeyi gösterir
        tk.Label(ozet_frame, text=f"Toplam Harcanan: {self.para_formatla(toplam_harcanan)} TL", font=("Segoe UI", 13), bg="#232936", fg="#f1f2f6").pack()  # Toplam harcanan bütçeyi gösterir
        tk.Label(ozet_frame, text=f"Toplam Kalan: {self.para_formatla(toplam_kalan)} TL", font=("Segoe UI", 13, "bold"), bg="#232936", fg="#00cec9").pack(pady=(0,10))  # Toplam kalan bütçeyi gösterir

    def yeni_kategori_ekle(self):  # Yeni kategori ekler
        detay_pencere = tk.Toplevel(self.pencere)  # Yeni pencere oluşturur
        detay_pencere.title("Yeni Kategori Ekle")  # Pencere başlığını ayarlar
        detay_pencere.geometry("400x300")  # Pencere boyutunu ayarlar
        detay_pencere.configure(bg="#181c22")  # Pencere arka plan rengini ayarlar
        detay_pencere.resizable(False, False)  # Pencere boyutunu sabitler

        detay_pencere.update_idletasks()  # Pencere güncellemelerini bekler
        width = detay_pencere.winfo_width()  # Pencere genişliğini alır
        height = detay_pencere.winfo_height()  # Pencere yüksekliğini alır
        x = (detay_pencere.winfo_screenwidth() // 2) - (width // 2)  # Pencereyi ekranın ortasına yerleştirir
        y = (detay_pencere.winfo_screenheight() // 2) - (height // 2)  # Pencereyi ekranın ortasına yerleştirir
        detay_pencere.geometry('{}x{}+{}+{}'.format(width, height, x, y))  # Pencereyi konumlandırır

        tk.Label(detay_pencere, text="Yeni Kategori Ekle", font=("Segoe UI", 22, "bold"), bg="#181c22", fg="#f1f2f6").pack(pady=30)  # Başlık yazısını oluşturur

        def kutu(label):  # Giriş kutusu oluşturma fonksiyonu
            frame = tk.Frame(detay_pencere, bg="#181c22")  # Kutu çerçevesini oluşturur
            frame.pack(pady=20)  # Çerçeveyi yerleştirir
            tk.Label(frame, text=label, font=("Segoe UI", 13, "bold"), bg="#181c22", fg="#8e99a8").pack(anchor="w")  # Etiketi oluşturur
            shadow = tk.Frame(frame, bg="#101217")  # Gölge çerçevesini oluşturur
            shadow.pack()  # Gölge çerçevesini yerleştirir
            e = tk.Entry(shadow, font=("Segoe UI", 13), width=20, bd=0, relief="flat", bg="#232936", fg="#f1f2f6", highlightthickness=2, highlightbackground="#2d9cdb", highlightcolor="#00cec9")  # Giriş kutusunu oluşturur
            e.pack(ipady=6, pady=2, padx=2)  # Giriş kutusunu yerleştirir
            return e  # Giriş kutusunu döndürür

        kategori_adi = kutu("Kategori Adı:")  # Kategori adı giriş kutusunu oluşturur

        def kategori_kaydet():  # Kategori kaydetme fonksiyonu
            try:
                yeni_kategori = kategori_adi.get().strip()  # Kategori adını alır
                if not yeni_kategori:  # Kategori adı boşsa
                    raise ValueError("Kategori adı boş olamaz!")  # Hata mesajı gösterir
                if yeni_kategori in self.kategoriler:  # Kategori zaten varsa
                    raise ValueError("Bu kategori zaten mevcut!")  # Hata mesajı gösterir
                self.kategoriler.append(yeni_kategori)  # Yeni kategoriyi listeye ekler
                self.cursor.execute("INSERT INTO kategoriler (kullanici_id, kategori, ayrilan, harcanan, kalan) VALUES (?, ?, ?, ?, ?)",  # Yeni kategoriyi veritabanına ekler
                                  (self.kullanici_id, yeni_kategori, 0, 0, 0))
                self.db.commit()  # Değişiklikleri kaydeder
                messagebox.showinfo("Başarılı", "Yeni kategori başarıyla eklendi!")  # Başarı mesajı gösterir
                detay_pencere.destroy()  # Pencereyi kapatır
                self.kategori_ekranina_gec()  # Kategori ekranını yeniler
            except ValueError as e:  # Değer hatası olursa
                messagebox.showerror("Hata", str(e))  # Hata mesajı gösterir
            except Exception as e:  # Başka bir hata olursa
                messagebox.showerror("Hata", f"Kategori eklenirken bir hata oluştu: {e}")  # Hata mesajı gösterir

        button_frame = tk.Frame(detay_pencere, bg="#181c22")  # Buton çerçevesini oluşturur
        button_frame.pack(pady=20)  # Çerçeveyi yerleştirir

        tk.Button(button_frame, text="Kategori Ekle", command=kategori_kaydet,  # Kategori ekle butonunu oluşturur
                  bg="#2d9cdb", fg="#f1f2f6", font=("Segoe UI", 13, "bold"),
                  activebackground="#00cec9", activeforeground="#232936",
                  bd=0, relief="flat", width=14, height=1, cursor="hand2").pack(side="left", padx=10)  # Butonu yerleştirir

        tk.Button(button_frame, text="İptal", command=detay_pencere.destroy,  # İptal butonunu oluşturur
                  bg="#232936", fg="#00cec9", font=("Segoe UI", 13, "bold"),
                  activebackground="#2d9cdb", activeforeground="#f1f2f6",
                  bd=0, relief="flat", width=14, height=1, cursor="hand2").pack(side="left", padx=10)  # Butonu yerleştirir

    def baslat(self):  # Programı başlatır
        self.pencere.mainloop()  # Ana döngüyü başlatır

if __name__ == "__main__":  # Programı çalıştırır
    uygulama = ButceTakipUygulamasi()  # Uygulama nesnesini oluşturur
    uygulama.baslat()  # Uygulamayı başlatır
    