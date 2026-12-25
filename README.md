# Kişisel Finans Takip Sistemi

[Türkçe](#türkçe) | [English](#english)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-blue)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

![Kısa tanıtım videosu / Short demo](docs/ekran-goruntuleri/tanitim.gif)

| | |
|---|---|
| ![Karşılama](docs/ekran-goruntuleri/01-karsilama.png) Karşılama ekranı / Welcome | ![Kayıt](docs/ekran-goruntuleri/04-kayit.png) Kayıt ekranı / Registration |
| ![Bütçe kategorileri](docs/ekran-goruntuleri/02-butce-kategorileri.png) Bütçe kategorileri / Categories | ![Bütçe raporu](docs/ekran-goruntuleri/03-butce-raporu.png) Bütçe raporu / Budget report |

<sub>Görüntüler örnek verilerle alınmıştır. / Captured with sample data.</sub>

---

## Türkçe

### Bu proje ne işe yarar?
"Bu ay param nereye gitti?" sorusuna cevap veren basit bir bütçe programıdır. Gıda, ulaşım, barınma gibi başlıklara ne kadar para ayırdığınızı ve ne kadar harcadığınızı yazarsınız. Program her başlıkta ne kadar kaldığını hesaplar ve hepsini tek bir raporda toplar.

### Nasıl kullanılır?
1. Adınızı ve soyadınızı yazıp **Kayıt Ol** ile yaşınızı, maaşınızı ve şifrenizi girersiniz. Daha önce kayıt olduysanız **Giriş Yap** yeterlidir.
2. Bir kategoriye tıklayıp ayrılan ve harcanan tutarı yazar, **Hesapla** düğmesine basarsınız. Program kalan tutarı bulur ve bilgiyi otomatik kaydeder.
3. Listede olmayan bir başlık için **+ Kategori Ekle** düğmesini kullanırsınız.
4. **Sonuç Raporu** ile genel özeti görürsünüz.

**Örnek:** Gıdaya 6.000 TL ayırıp 4.200 TL harcadıysanız program kalan tutarı 1.800 TL olarak gösterir.

### Özellikler
- Birden fazla kullanıcı: herkes kendi hesabıyla girer.
- Dokuz hazır kategori: Gıda, Ulaşım, Barınma, Eğitim, Vergi, Eğlence, Faturalar, Sağlık, Yatırım
- Kendi kategorinizi ekleme ve bütün kategorileri sıfırlama
- Kategori bazında ve toplamda ayrılan, harcanan ve kalan tutar
- Para tutarlarında otomatik binlik ayırıcı (12.000 TL)
- Şifreler okunabilir hâlde değil, geri çevrilemeyen bir özet (PBKDF2) olarak saklanır.

### Dosyalar
| Dosya | Açıklama |
|---|---|
| `butce_takip.py` | Programın kendisi |
| `veritabani_goruntule.py` | Veritabanındaki kayıtları komut penceresinde gösterir |
| `butce_takip.spec` | Programı `.exe` yapma ayarı |
| `butce_takip_ozeti_basit.pdf` | Programın kısa kullanım özeti |

### Kullanılan teknolojiler
| Teknoloji | Ne için kullanıldı? |
|---|---|
| **Python 3** | Programın kendisi |
| **Tkinter** | Pencereler ve formlar |
| **SQLite** | Bilgilerin saklandığı veritabanı |
| **PyInstaller** (isteğe bağlı) | `.exe` dosyası oluşturma |

### Veritabanı
Ayrı bir veritabanı kurmanız gerekmez. Program ilk açıldığında `butce_takip.db` adlı tek bir dosya oluşturur.

| Tablo | Alanlar |
|---|---|
| `kullanicilar` | `isim`, `soyisim`, `sifre` (özet), `yas`, `maas` |
| `kategoriler` | `kullanici_id`, `kategori`, `ayrilan`, `harcanan`, `kalan` |

`kullanici_id` alanı, her kategorinin hangi kullanıcıya ait olduğunu belirtir.

> Veritabanı dosyası GitHub'a yüklenmez, bilgileriniz sadece kendi bilgisayarınızda kalır.

### Kurulum
**1. Projeyi indirin.** İki yoldan biri yeterlidir:

- **Kolay yol:** Bu sayfanın üstündeki yeşil **Code** düğmesine basın, **Download ZIP** seçin ve inen dosyayı klasöre çıkarın.
- **Git ile:**
  ```bash
  git clone https://github.com/MertCanTIRIK/kisisel-finans-takip-sistemi.git
  cd kisisel-finans-takip-sistemi
  ```

**2. Python'u kurun.** [python.org](https://www.python.org/downloads/) adresinden Python 3.10 veya üstünü indirin. Windows'ta kurulum ekranındaki **"Add python.exe to PATH"** kutusunu işaretleyin, yoksa komutlar çalışmaz.

**3. Proje klasöründe bir komut penceresi açın.** Windows'ta klasörün adres çubuğuna `cmd` yazıp Enter'a basmanız yeterli.

**4. Çalıştırın.** Ek paket kurmanız gerekmez:
```bash
python butce_takip.py
```

**İsteğe bağlı: `.exe` oluşturma.** Python kurulu olmayan bir Windows bilgisayarda çalıştırmak için:
```bash
pip install pyinstaller
pyinstaller butce_takip.spec
```
Oluşan dosya `dist` klasöründe olur.

### Sık karşılaşılan sorunlar
| Sorun | Çözüm |
|---|---|
| Girdiğim tutar kaydedilmedi | Tutarı yazdıktan sonra kategori penceresindeki **Hesapla** düğmesine basın. |
| Şifremi unuttum | Şifre geri okunamaz. Yeni bir hesap açmanız gerekir. |
| Linux'ta `No module named tkinter` | `sudo apt install python3-tk` |

### Kendinize uyarlama
- **Kategoriler:** `__init__` içindeki `self.kategoriler` listesi.
- **Para birimi:** `para_formatla` fonksiyonu ve ekrandaki "TL" yazıları.
- **Renkler:** `#181c22` ve `#00cec9` gibi renk kodları.

---

## English

### What does this project do?
It is a simple budget program that answers the question "where did my money go this month?". You write how much you set aside and how much you spent for headings such as food, transport and housing. The program calculates what is left in each one and puts everything together in a single report.

### How do you use it?
1. Enter your name, choose **Kayıt Ol** (Sign up) and fill in your age, salary and password. If you already have an account, **Giriş Yap** (Log in) is enough.
2. Click a category, enter the allocated and spent amounts and press **Hesapla** (Calculate). The remaining amount is found and saved automatically.
3. Use **+ Kategori Ekle** (Add category) for a heading that is not on the list.
4. Press **Sonuç Raporu** (Report) to see the overall summary.

**Example:** if you set aside 6,000 TL for food and spent 4,200 TL, the program shows 1,800 TL remaining.

### Features
- Several users, each with their own account
- Nine default categories: food, transport, housing, education, tax, entertainment, bills, health, investment
- Custom categories and a reset option
- Allocated, spent and remaining amounts per category and in total
- Automatic thousands separator for money amounts
- Passwords are stored as one-way PBKDF2 hashes, never as readable text

### Files
| File | Description |
|---|---|
| `butce_takip.py` | The program itself |
| `veritabani_goruntule.py` | Prints the database records in the command window |
| `butce_takip.spec` | Settings for building an `.exe` |
| `butce_takip_ozeti_basit.pdf` | Short user summary (in Turkish) |

### Tech stack
| Technology | Used for |
|---|---|
| **Python 3** | The program itself |
| **Tkinter** | Windows and forms |
| **SQLite** | The database |
| **PyInstaller** (optional) | Building an `.exe` file |

### Database
No separate database is needed. On first launch the program creates a single file named `butce_takip.db`.

| Table | Fields |
|---|---|
| `kullanicilar` (users) | `isim` name, `soyisim` surname, `sifre` password hash, `yas` age, `maas` salary |
| `kategoriler` (categories) | `kullanici_id` user, `kategori` category, `ayrilan` allocated, `harcanan` spent, `kalan` remaining |

The `kullanici_id` field shows which user a category belongs to.

> The database file is not uploaded to GitHub; your data stays on your own computer.

### Installation
**1. Download the project.** Either way works:

- **Easy way:** press the green **Code** button at the top of this page, choose **Download ZIP** and extract the file.
- **With Git:**
  ```bash
  git clone https://github.com/MertCanTIRIK/kisisel-finans-takip-sistemi.git
  cd kisisel-finans-takip-sistemi
  ```

**2. Install Python.** Get Python 3.10 or newer from [python.org](https://www.python.org/downloads/). On Windows, tick **"Add python.exe to PATH"** in the installer, otherwise the commands will not work.

**3. Open a command window in the project folder.** On Windows, type `cmd` in the folder's address bar and press Enter.

**4. Run it.** No extra packages are needed:
```bash
python butce_takip.py
```

**Optional: build an `.exe`** to run it on a Windows computer without Python:
```bash
pip install pyinstaller
pyinstaller butce_takip.spec
```
The result is placed in the `dist` folder.

### Common problems
| Problem | Solution |
|---|---|
| The amount I entered was not saved | Press **Hesapla** (Calculate) in the category window after typing it. |
| I forgot my password | It cannot be read back. You need to create a new account. |
| `No module named tkinter` on Linux | `sudo apt install python3-tk` |

### Customizing
- **Categories:** the `self.kategoriler` list in `__init__`.
- **Currency:** the `para_formatla` function and the "TL" labels.
- **Colors:** color codes such as `#181c22` and `#00cec9`.

---

**Geliştirici / Developer:** Mert Can Tırık

Tüm hakları saklıdır. Bu depo portföy amacıyla paylaşılmıştır. / All rights reserved. Shared for portfolio purposes.
