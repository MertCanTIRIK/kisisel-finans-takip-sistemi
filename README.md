# Kişisel Finans Takip Sistemi

[Türkçe](#türkçe) | [English](#english)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-blue)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

| | | |
|---|---|---|
| ![Karşılama](docs/ekran-goruntuleri/01-karsilama.png) | ![Bütçe kategorileri](docs/ekran-goruntuleri/02-butce-kategorileri.png) | ![Bütçe raporu](docs/ekran-goruntuleri/03-butce-raporu.png) |
| Karşılama ekranı | Bütçe kategorileri | Bütçe raporu |

---

## Türkçe

### Hakkında
Kişisel bütçeyi kategorilere ayırarak takip etmeyi sağlayan bir masaüstü uygulamasıdır. Kullanıcı her kategori için ne kadar para ayırdığını ve ne kadar harcadığını girer, program kalan tutarı ve genel özeti hesaplar.

### Özellikler
- Kullanıcı kaydı ve girişi (ad, soyad, şifre, yaş, maaş)
- Hazır kategoriler: Gıda, Ulaşım, Barınma, Eğitim, Vergi, Eğlence, Faturalar, Sağlık, Yatırım
- Yeni kategori ekleme
- Her kategori için ayrılan, harcanan ve kalan tutar
- Toplam ayrılan, harcanan ve kalan tutarları gösteren bütçe raporu
- Kategorileri sıfırlama
- Para girişlerinde otomatik binlik ayırıcı (12.000 TL)

### Dosyalar
| Dosya | Açıklama |
|---|---|
| `PROJENİN EN GÜNCEL HALİ.py` | Uygulamanın kendisi |
| `PROJENİN EN GÜNCEL HALİ.spec` | PyInstaller ile `.exe` oluşturma ayarı |
| `veritabanı_görme.py` | Veritabanındaki kayıtları konsola yazdıran yardımcı betik |
| `butce_takip_ozeti_basit.pdf` | Uygulamanın kullanım özeti |

### Kullanılan teknolojiler
- **Python 3**
- **Tkinter** (masaüstü arayüz)
- **SQLite** (veritabanı)
- **PyInstaller** (isteğe bağlı, `.exe` oluşturmak için)

### Veritabanı
Program ilk açıldığında çalıştığı klasörde `butce_takip.db` dosyasını kendisi oluşturur.

| Tablo | Alanlar |
|---|---|
| `kullanicilar` | `id`, `isim`, `soyisim`, `sifre`, `yas`, `maas` |
| `kategoriler` | `id`, `kullanici_id`, `kategori`, `ayrilan`, `harcanan`, `kalan` |

> Veritabanı dosyası `.gitignore` ile GitHub'a yüklenmez.

### Kurulum
Ek kütüphane gerekmez, Python ile birlikte gelen Tkinter yeterlidir.
```bash
python "PROJENİN EN GÜNCEL HALİ.py"
```

`.exe` oluşturmak için:
```bash
pip install pyinstaller
pyinstaller "PROJENİN EN GÜNCEL HALİ.spec"
```

### Kendinize uyarlama
- **Kategoriler:** `__init__` içindeki `self.kategoriler` listesini kendi kategorilerinizle değiştirin.
- **Para birimi:** `para_formatla` fonksiyonu ve ekrandaki "TL" yazılarıyla para birimini değiştirebilirsiniz.
- **Renkler:** Arayüz koyu temalıdır; `#181c22`, `#00cec9` gibi renk kodlarını değiştirerek temayı değiştirebilirsiniz.

---

## English

### About
A desktop app for tracking a personal budget by category. For each category the user enters the allocated and spent amounts, and the app calculates the remaining amount and an overall summary.

### Features
- User registration and login (name, surname, password, age, salary)
- Default categories (food, transport, housing, education, tax, entertainment, bills, health, investment) and custom categories
- Allocated, spent and remaining amount per category
- Budget report with totals
- Category reset
- Automatic thousands separator for money inputs

### Tech stack
Python 3, Tkinter and SQLite. PyInstaller is optional for building an `.exe`.

### Database
On first launch the app creates `butce_takip.db` with two tables: `kullanicilar` (users) and `kategoriler` (categories). The database file is excluded from Git.

### Getting started
```bash
python "PROJENİN EN GÜNCEL HALİ.py"
```

### Customizing
- Edit `self.kategoriler` in `__init__` to change the default categories.
- Change `para_formatla` and the "TL" labels for a different currency.
- Change the color codes (for example `#181c22`, `#00cec9`) for a different theme.

---

**Geliştirici / Developer:** Mert Can Tırık

Tüm hakları saklıdır. Bu depo portföy amacıyla paylaşılmıştır. / All rights reserved. Shared for portfolio purposes.
