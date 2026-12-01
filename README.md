# Hayvan Barınağı Sahiplendirme ve Yönetim Sistemi

## Öğrenci Bilgileri
- **Ad Soyad:** Yeşim Ak
- **Öğrenci No:** 20252425226
- **Section:** Section 1 (Bireysel Proje)
- **GitHub Kullanıcı Adı:** ywssimm
- **GitHub Depo Bağlantısı:** https://github.com/ywssimm/S1_20252425226_HayvanBarinagi

## Projenin Amacı
Barınaktaki kedi, köpek, hamster ve kuşların kayıtlarını; kafes kapasite ve doluluk durumlarını; çalışanların görev ve mezuniyet bilgilerini; sahiplenme başvurularını ve türe özel uygunluk kurallarına göre sahiplendirme süreçlerini yöneten masaüstü uygulamasıdır.

## Kullanılan Teknolojiler
- **Programlama Dili:** Python 3
- **GUI Modülü:** Tkinter (`CustomTkinter` & `ttk`, 5 sekmeli arayüz)
- **Veri Tabanı:** SQLite (`kod/barinak.db`, 5 normalize tablo)

## Proje Mimarisi ve OOP Sınıfları (GUI Hariç 10 Sınıf)
- `kod/models/hayvan.py`: `Hayvan` (ebeveyn sınıf) ve kalıtım alan `Kedi`, `Kopek`, `Hamster`, `Kus` sınıfları (türe özel `sahiplendirmeye_uygun_mu()` kuralları ve `@property` doğrulamaları)
- `kod/models/kafes.py`: `Kafes` sınıfı (tür ve kapasite kontrolü)
- `kod/models/calisan.py`: `Calisan` sınıfı (görev, mezuniyet ve telefon doğrulaması)
- `kod/models/basvuran.py`: `Basvuran` sınıfı (ev tipi, iletişim ve uygunluk özellikleri)
- `kod/models/sahiplendirme.py`: `Sahiplendirme` sınıfı (başvuru onay/red iş kuralları)
- `kod/database/veritabani.py`: `VeriTabani` sınıfı (tüm parametreli SQLite CRUD sorguları)
- `kod/gui/ana_pencere.py`: `AnaPencere` (5 sekmeli masaüstü arayüzü)
- `kod/main.py`: Uygulama başlangıç dosyası

## Kurulum ve Çalıştırma
1. Projeyi PyCharm ile açın (Python 3.10+ önerilir).
2. Harici kütüphane gerekmez (standart `CustomTkinter` ve `sqlite3` kullanılır). İsteğe bağlı kontrol için:
   `pip install -r kod/requirements.txt`
3. Uygulamayı başlatın:
   `python kod/main.py`

## Yapay Zekâ Kullanım Beyanı
- **Arayüz (GUI) tasarımı ve kodu (`kod/gui/ana_pencere.py`):** Yerleşim, toz pembe tema ve Tkinter arayüz kodlamasında Gemini'den destek alınmıştır.
- **Python OOP iş mantığı (back end — `kod/models/`):** Yapay zekâ kullanılmamıştır; tüm sınıflar, kalıtım, kapsülleme ve iş kuralları tarafımdan yazılmıştır.
- **Veri tabanı (`veritabani.sql`):** Normalize tablo şeması ve SQL sorgu tasarımında Gemini'den destek alınmıştır.
- **Dokümantasyon (`README.md`, `sinif_diyagrami.pdf`, `sunum.pptx`):** Dokümantasyon ve diyagram hazırlığında Gemini'den destek alınmıştır.