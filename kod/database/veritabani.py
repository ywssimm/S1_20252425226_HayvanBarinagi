import os
import sqlite3

from models.basvuran import Basvuran
from models.calisan import Calisan
from models.hayvan import Hamster, Hayvan, Kedi, Kopek, Kus
from models.kafes import Kafes
from models.sahiplendirme import Sahiplendirme


class VeriTabani:
    """Tum SQLite veri tabani islemlerini tek sinifta toplayan veri erisim sinifi."""

    def __init__(self, db_yolu=None):
        if db_yolu is None:
            kod_klasoru = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_yolu = os.path.join(kod_klasoru, "barinak.db")
        self.db_yolu = db_yolu
        self.tablolari_olustur()
        self.ornek_veri_ekle()

    def _baglan(self):
        baglanti = sqlite3.connect(self.db_yolu)
        baglanti.row_factory = sqlite3.Row
        baglanti.execute("PRAGMA foreign_keys = ON;")
        return baglanti

    def tablolari_olustur(self):
        with self._baglan() as baglanti:
            baglanti.executescript(
                """
                CREATE TABLE IF NOT EXISTS calisanlar (
                    calisan_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    ad_soyad         TEXT NOT NULL,
                    gorev            TEXT NOT NULL CHECK (gorev IN ('Veteriner Hekim', 'Veteriner Teknikeri', 'Bakici', 'Koordinator')),
                    mezuniyet        TEXT NOT NULL,
                    telefon          TEXT NOT NULL UNIQUE,
                    ise_giris_tarihi TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS kafesler (
                    kafes_id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    kafes_no         TEXT NOT NULL UNIQUE,
                    uygun_tur        TEXT NOT NULL CHECK (uygun_tur IN ('Kedi', 'Kopek', 'Hamster', 'Kus')),
                    kapasite         INTEGER NOT NULL CHECK (kapasite > 0),
                    aciklama         TEXT
                );
                CREATE TABLE IF NOT EXISTS hayvanlar (
                    hayvan_id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    ad                 TEXT NOT NULL,
                    tur                TEXT NOT NULL CHECK (tur IN ('Kedi', 'Kopek', 'Hamster', 'Kus')),
                    yas                INTEGER NOT NULL CHECK (yas >= 0),
                    cinsiyet           TEXT NOT NULL CHECK (cinsiyet IN ('Disi', 'Erkek')),
                    asi_tamam          INTEGER NOT NULL DEFAULT 0 CHECK (asi_tamam IN (0, 1)),
                    durum              TEXT NOT NULL DEFAULT 'Barinakta'
                                       CHECK (durum IN ('Barinakta', 'Rezerve', 'Sahiplendirildi')),
                    kafes_id           INTEGER,
                    sorumlu_calisan_id INTEGER,
                    kisirlastirildi    INTEGER DEFAULT 0 CHECK (kisirlastirildi IN (0, 1)),
                    ev_ici_uyumlu      INTEGER DEFAULT 1 CHECK (ev_ici_uyumlu IN (0, 1)),
                    boyut              TEXT CHECK (boyut IN ('Kucuk', 'Orta', 'Buyuk') OR boyut IS NULL),
                    egitim_durumu      TEXT,
                    gece_aktif         INTEGER DEFAULT 0 CHECK (gece_aktif IN (0, 1)),
                    konusma_yetenegi   INTEGER DEFAULT 0 CHECK (konusma_yetenegi IN (0, 1)),
                    gelis_tarihi       TEXT NOT NULL,
                    FOREIGN KEY (kafes_id) REFERENCES kafesler(kafes_id) ON DELETE SET NULL,
                    FOREIGN KEY (sorumlu_calisan_id) REFERENCES calisanlar(calisan_id) ON DELETE SET NULL
                );
                CREATE TABLE IF NOT EXISTS basvuranlar (
                    basvuran_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                    ad_soyad         TEXT NOT NULL,
                    telefon          TEXT NOT NULL UNIQUE,
                    eposta           TEXT NOT NULL UNIQUE,
                    ev_tipi          TEXT NOT NULL CHECK (ev_tipi IN ('Apartman', 'Bahceli')),
                    bahce_var        INTEGER NOT NULL DEFAULT 0 CHECK (bahce_var IN (0, 1)),
                    pencere_filesi   INTEGER NOT NULL DEFAULT 0 CHECK (pencere_filesi IN (0, 1)),
                    kafes_hazir      INTEGER NOT NULL DEFAULT 0 CHECK (kafes_hazir IN (0, 1))
                );
                CREATE TABLE IF NOT EXISTS sahiplendirmeler (
                    islem_id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    hayvan_id        INTEGER NOT NULL,
                    basvuran_id      INTEGER NOT NULL,
                    calisan_id       INTEGER,
                    basvuru_tarihi   TEXT NOT NULL,
                    onay_durumu      TEXT NOT NULL DEFAULT 'Beklemede'
                                     CHECK (onay_durumu IN ('Beklemede', 'Onaylandi', 'Reddedildi')),
                    notlar           TEXT,
                    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(hayvan_id) ON DELETE RESTRICT,
                    FOREIGN KEY (basvuran_id) REFERENCES basvuranlar(basvuran_id) ON DELETE RESTRICT,
                    FOREIGN KEY (calisan_id) REFERENCES calisanlar(calisan_id) ON DELETE SET NULL
                );
                """
            )

    def ornek_veri_ekle(self):
        with self._baglan() as baglanti:
            if baglanti.execute("SELECT COUNT(*) FROM calisanlar").fetchone()[0] > 0:
                return
            baglanti.executemany(
                "INSERT INTO calisanlar (ad_soyad, gorev, mezuniyet, telefon, ise_giris_tarihi) VALUES (?, ?, ?, ?, ?)",
                [
                    ("Yeşim Ak", "Veteriner Hekim", "Dokuz Eylül Üniv. Veteriner Fakültesi", "05321002030", "2024-03-15"),
                    ("Aybüke Gözde Aydın", "Veteriner Teknikeri", "Ege Üniv. Laborant ve Veteriner Sağlık", "05332003040", "2025-01-10"),
                    ("Kemal Arda Günercan", "Bakici", "Lise Mezunu - Hayvan Bakım Sertifikalı", "05343004050", "2025-06-01"),
                ],
            )
            baglanti.executemany(
                "INSERT INTO kafesler (kafes_no, uygun_tur, kapasite, aciklama) VALUES (?, ?, ?, ?)",
                [
                    ("KD-01", "Kedi", 5, "Güneş alan kedi odası"),
                    ("KP-01", "Kopek", 4, "Bahçeli büyük köpek alanı"),
                    ("HM-01", "Hamster", 6, "Sessiz kemirgen kafes bölümü"),
                    ("KS-01", "Kus", 5, "Geniş kuş kafes alanı"),
                ],
            )
            baglanti.executemany(
                """
                INSERT INTO hayvanlar (
                    ad, tur, yas, cinsiyet, asi_tamam, durum, kafes_id, sorumlu_calisan_id,
                    kisirlastirildi, ev_ici_uyumlu, boyut, egitim_durumu, gece_aktif, konusma_yetenegi, gelis_tarihi
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    ("Dişsiz", "Kedi", 2, "Erkek", 1, "Barinakta", 1, 1, 1, 1, None, None, 0, 0, "2026-10-12"),
                    ("Hera", "Kedi", 1, "Disi", 1, "Barinakta", 1, 1, 1, 1, None, None, 0, 0, "2026-10-15"),
                    ("Pizza", "Kedi", 3, "Disi", 1, "Barinakta", 1, 2, 1, 1, None, None, 0, 0, "2026-10-18"),
                    ("Rex", "Kopek", 3, "Erkek", 1, "Barinakta", 2, 1, 1, 0, "Buyuk", "Temel İtaat", 0, 0, "2026-10-20"),
                    ("Vegas", "Kopek", 2, "Disi", 1, "Barinakta", 2, 2, 1, 0, "Orta", "Temel İtaat", 0, 0, "2026-10-24"),
                    ("Gümüş", "Kopek", 4, "Erkek", 1, "Barinakta", 2, 3, 1, 0, "Buyuk", "İleri İtaat", 0, 0, "2026-10-28"),
                    ("Limon", "Kus", 1, "Disi", 1, "Barinakta", 4, 3, 0, 1, None, None, 0, 1, "2026-11-01"),
                    ("Erik", "Kus", 2, "Erkek", 1, "Barinakta", 4, 3, 0, 1, None, None, 0, 0, "2026-11-04"),
                    ("Mango", "Kus", 1, "Disi", 1, "Barinakta", 4, 2, 0, 1, None, None, 0, 1, "2026-11-08"),
                    ("Fındık", "Hamster", 1, "Erkek", 1, "Barinakta", 3, 2, 0, 1, None, None, 1, 0, "2026-11-10"),
                ],
            )
            baglanti.executemany(
                "INSERT INTO basvuranlar (ad_soyad, telefon, eposta, ev_tipi, bahce_var, pencere_filesi, kafes_hazir) VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    ("Alya Demir", "05321112233", "alya.demir@ornek.com", "Apartman", 0, 1, 1),
                    ("Seda Kaya", "05334445566", "gulcin.kaya@ornek.com", "Bahceli", 1, 1, 0),
                    ("Mustafa Yılmaz", "05345556677", "mustafa.gulec@ornek.com", "Bahceli", 1, 0, 1),
                ],
            )

    def calisan_ekle(self, calisan: Calisan):
        with self._baglan() as baglanti:
            return baglanti.execute(
                "INSERT INTO calisanlar (ad_soyad, gorev, mezuniyet, telefon, ise_giris_tarihi) VALUES (?, ?, ?, ?, ?)",
                (calisan.ad_soyad, calisan.gorev, calisan.mezuniyet, calisan.telefon, calisan.ise_giris_tarihi),
            ).lastrowid

    def calisanlari_listele(self):
        with self._baglan() as baglanti:
            return baglanti.execute("SELECT * FROM calisanlar ORDER BY calisan_id DESC").fetchall()

    def calisan_guncelle(self, calisan: Calisan):
        with self._baglan() as baglanti:
            baglanti.execute(
                "UPDATE calisanlar SET ad_soyad = ?, gorev = ?, mezuniyet = ?, telefon = ?, ise_giris_tarihi = ? WHERE calisan_id = ?",
                (calisan.ad_soyad, calisan.gorev, calisan.mezuniyet, calisan.telefon, calisan.ise_giris_tarihi, calisan.calisan_id),
            )

    def calisan_sil(self, calisan_id):
        with self._baglan() as baglanti:
            baglanti.execute("DELETE FROM calisanlar WHERE calisan_id = ?", (calisan_id,))

    def kafes_ekle(self, kafes: Kafes):
        with self._baglan() as baglanti:
            return baglanti.execute(
                "INSERT INTO kafesler (kafes_no, uygun_tur, kapasite, aciklama) VALUES (?, ?, ?, ?)",
                (kafes.kafes_no, kafes.uygun_tur, kafes.kapasite, kafes.aciklama),
            ).lastrowid

    def kafesleri_listele(self):
        with self._baglan() as baglanti:
            return baglanti.execute(
                """
                SELECT k.*, COUNT(CASE WHEN h.durum != 'Sahiplendirildi' THEN 1 END) AS mevcut_hayvan
                FROM kafesler k LEFT JOIN hayvanlar h ON k.kafes_id = h.kafes_id
                GROUP BY k.kafes_id ORDER BY k.kafes_no
                """
            ).fetchall()

    def kafes_getir(self, kafes_id):
        with self._baglan() as baglanti:
            s = baglanti.execute(
                """
                SELECT k.*, COUNT(CASE WHEN h.durum != 'Sahiplendirildi' THEN 1 END) AS mevcut_hayvan
                FROM kafesler k LEFT JOIN hayvanlar h ON k.kafes_id = h.kafes_id
                WHERE k.kafes_id = ? GROUP BY k.kafes_id
                """,
                (kafes_id,),
            ).fetchone()
            if not s:
                return None
            return Kafes(s["kafes_no"], s["uygun_tur"], s["kapasite"], s["aciklama"], s["mevcut_hayvan"], s["kafes_id"])

    def kafes_guncelle(self, kafes: Kafes):
        with self._baglan() as baglanti:
            baglanti.execute(
                "UPDATE kafesler SET kafes_no = ?, uygun_tur = ?, kapasite = ?, aciklama = ? WHERE kafes_id = ?",
                (kafes.kafes_no, kafes.uygun_tur, kafes.kapasite, kafes.aciklama, kafes.kafes_id),
            )

    def kafes_sil(self, kafes_id):
        with self._baglan() as baglanti:
            baglanti.execute("DELETE FROM kafesler WHERE kafes_id = ?", (kafes_id,))

    def _satirdan_hayvan_olustur(self, s):
        ortak = dict(
            ad=s["ad"], yas=s["yas"], cinsiyet=s["cinsiyet"], asi_tamam=s["asi_tamam"],
            durum=s["durum"], kafes_id=s["kafes_id"], sorumlu_calisan_id=s["sorumlu_calisan_id"],
            gelis_tarihi=s["gelis_tarihi"], hayvan_id=s["hayvan_id"],
        )
        if s["tur"] == "Kedi":
            return Kedi(**ortak, kisirlastirildi=s["kisirlastirildi"], ev_ici_uyumlu=s["ev_ici_uyumlu"])
        if s["tur"] == "Kopek":
            return Kopek(**ortak, boyut=s["boyut"] or "Orta", egitim_durumu=s["egitim_durumu"])
        if s["tur"] == "Hamster":
            return Hamster(**ortak, gece_aktif=s["gece_aktif"])
        if s["tur"] == "Kus":
            return Kus(**ortak, konusma_yetenegi=s["konusma_yetenegi"])
        return Hayvan(tur=s["tur"], **ortak)

    def hayvan_ekle(self, hayvan: Hayvan):
        if hayvan.kafes_id:
            kafes = self.kafes_getir(hayvan.kafes_id)
            if kafes:
                uygun, mesaj = kafes.hayvan_alabilir_mi(hayvan.tur)
                if not uygun:
                    raise ValueError(mesaj)
        with self._baglan() as baglanti:
            return baglanti.execute(
                """
                INSERT INTO hayvanlar (
                    ad, tur, yas, cinsiyet, asi_tamam, durum, kafes_id, sorumlu_calisan_id,
                    kisirlastirildi, ev_ici_uyumlu, boyut, egitim_durumu, gece_aktif, konusma_yetenegi, gelis_tarihi
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    hayvan.ad, hayvan.tur, hayvan.yas, hayvan.cinsiyet, int(hayvan.asi_tamam),
                    hayvan.durum, hayvan.kafes_id, hayvan.sorumlu_calisan_id,
                    int(getattr(hayvan, "kisirlastirildi", False)), int(getattr(hayvan, "ev_ici_uyumlu", True)),
                    getattr(hayvan, "boyut", None), getattr(hayvan, "egitim_durumu", None),
                    int(getattr(hayvan, "gece_aktif", False)), int(getattr(hayvan, "konusma_yetenegi", False)),
                    hayvan.gelis_tarihi,
                ),
            ).lastrowid

    def hayvanlari_listele(self, tur_filtre="Tumu", durum_filtre="Tumu"):
        sorgu = """
            SELECT h.*, k.kafes_no, c.ad_soyad AS calisan_adi
            FROM hayvanlar h
            LEFT JOIN kafesler k ON h.kafes_id = k.kafes_id
            LEFT JOIN calisanlar c ON h.sorumlu_calisan_id = c.calisan_id
            WHERE 1 = 1
        """
        param = []
        if tur_filtre and tur_filtre != "Tumu":
            sorgu += " AND h.tur = ?"
            param.append(tur_filtre)
        if durum_filtre and durum_filtre != "Tumu":
            sorgu += " AND h.durum = ?"
            param.append(durum_filtre)
        sorgu += " ORDER BY h.hayvan_id DESC"
        with self._baglan() as baglanti:
            return baglanti.execute(sorgu, param).fetchall()

    def hayvan_getir(self, hayvan_id):
        with self._baglan() as baglanti:
            s = baglanti.execute("SELECT * FROM hayvanlar WHERE hayvan_id = ?", (hayvan_id,)).fetchone()
            return self._satirdan_hayvan_olustur(s) if s else None

    def hayvan_guncelle(self, hayvan: Hayvan):
        mevcut = self.hayvan_getir(hayvan.hayvan_id)
        if hayvan.kafes_id and (not mevcut or mevcut.kafes_id != hayvan.kafes_id):
            kafes = self.kafes_getir(hayvan.kafes_id)
            if kafes:
                uygun, mesaj = kafes.hayvan_alabilir_mi(hayvan.tur)
                if not uygun:
                    raise ValueError(mesaj)
        with self._baglan() as baglanti:
            baglanti.execute(
                """
                UPDATE hayvanlar
                SET ad = ?, tur = ?, yas = ?, cinsiyet = ?, asi_tamam = ?, durum = ?,
                    kafes_id = ?, sorumlu_calisan_id = ?, kisirlastirildi = ?, ev_ici_uyumlu = ?,
                    boyut = ?, egitim_durumu = ?, gece_aktif = ?, konusma_yetenegi = ?
                WHERE hayvan_id = ?
                """,
                (
                    hayvan.ad, hayvan.tur, hayvan.yas, hayvan.cinsiyet, int(hayvan.asi_tamam),
                    hayvan.durum, hayvan.kafes_id, hayvan.sorumlu_calisan_id,
                    int(getattr(hayvan, "kisirlastirildi", False)), int(getattr(hayvan, "ev_ici_uyumlu", True)),
                    getattr(hayvan, "boyut", None), getattr(hayvan, "egitim_durumu", None),
                    int(getattr(hayvan, "gece_aktif", False)), int(getattr(hayvan, "konusma_yetenegi", False)),
                    hayvan.hayvan_id,
                ),
            )

    def hayvan_sil(self, hayvan_id):
        with self._baglan() as baglanti:
            baglanti.execute("DELETE FROM hayvanlar WHERE hayvan_id = ?", (hayvan_id,))

    def basvuran_ekle(self, basvuran: Basvuran):
        with self._baglan() as baglanti:
            return baglanti.execute(
                "INSERT INTO basvuranlar (ad_soyad, telefon, eposta, ev_tipi, bahce_var, pencere_filesi, kafes_hazir) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (basvuran.ad_soyad, basvuran.telefon, basvuran.eposta, basvuran.ev_tipi, int(basvuran.bahce_var), int(basvuran.pencere_filesi), int(basvuran.kafes_hazir)),
            ).lastrowid

    def basvuranlari_listele(self, arama=""):
        with self._baglan() as baglanti:
            if arama and arama.strip():
                desen = f"%{arama.strip()}%"
                return baglanti.execute("SELECT * FROM basvuranlar WHERE ad_soyad LIKE ? OR telefon LIKE ? ORDER BY basvuran_id DESC", (desen, desen)).fetchall()
            return baglanti.execute("SELECT * FROM basvuranlar ORDER BY basvuran_id DESC").fetchall()

    def basvuran_getir(self, basvuran_id):
        with self._baglan() as baglanti:
            s = baglanti.execute("SELECT * FROM basvuranlar WHERE basvuran_id = ?", (basvuran_id,)).fetchone()
            if not s:
                return None
            return Basvuran(s["ad_soyad"], s["telefon"], s["eposta"], s["ev_tipi"], s["bahce_var"], s["pencere_filesi"], s["kafes_hazir"], s["basvuran_id"])

    def basvuran_guncelle(self, basvuran: Basvuran):
        with self._baglan() as baglanti:
            baglanti.execute(
                "UPDATE basvuranlar SET ad_soyad = ?, telefon = ?, eposta = ?, ev_tipi = ?, bahce_var = ?, pencere_filesi = ?, kafes_hazir = ? WHERE basvuran_id = ?",
                (basvuran.ad_soyad, basvuran.telefon, basvuran.eposta, basvuran.ev_tipi, int(basvuran.bahce_var), int(basvuran.pencere_filesi), int(basvuran.kafes_hazir), basvuran.basvuran_id),
            )

    def basvuran_sil(self, basvuran_id):
        with self._baglan() as baglanti:
            baglanti.execute("DELETE FROM basvuranlar WHERE basvuran_id = ?", (basvuran_id,))

    def sahiplendirme_ekle(self, islem: Sahiplendirme):
        with self._baglan() as baglanti:
            return baglanti.execute(
                "INSERT INTO sahiplendirmeler (hayvan_id, basvuran_id, calisan_id, basvuru_tarihi, onay_durumu, notlar) VALUES (?, ?, ?, ?, ?, ?)",
                (islem.hayvan_id, islem.basvuran_id, islem.calisan_id, islem.basvuru_tarihi, islem.onay_durumu, islem.notlar),
            ).lastrowid

    def sahiplendirmeleri_listele(self):
        with self._baglan() as baglanti:
            return baglanti.execute(
                """
                SELECT s.islem_id, s.hayvan_id, h.ad AS hayvan_adi, h.tur,
                       s.basvuran_id, b.ad_soyad AS basvuran_adi,
                       c.ad_soyad AS calisan_adi, s.basvuru_tarihi, s.onay_durumu, s.notlar
                FROM sahiplendirmeler s
                JOIN hayvanlar h ON s.hayvan_id = h.hayvan_id
                JOIN basvuranlar b ON s.basvuran_id = b.basvuran_id
                LEFT JOIN calisanlar c ON s.calisan_id = c.calisan_id
                ORDER BY s.islem_id DESC
                """
            ).fetchall()

    def sahiplendirme_onayla(self, islem_id, calisan_id=None):
        with self._baglan() as baglanti:
            s = baglanti.execute("SELECT * FROM sahiplendirmeler WHERE islem_id = ?", (islem_id,)).fetchone()
            if not s:
                raise ValueError("Sahiplendirme kaydi bulunamadi.")
        islem = Sahiplendirme(s["hayvan_id"], s["basvuran_id"], s["calisan_id"], s["basvuru_tarihi"], s["onay_durumu"], s["notlar"], s["islem_id"])
        hayvan = self.hayvan_getir(islem.hayvan_id)
        basvuran = self.basvuran_getir(islem.basvuran_id)
        mesaj = islem.onayla(hayvan, basvuran, calisan_id=calisan_id)
        with self._baglan() as baglanti:
            baglanti.execute("UPDATE sahiplendirmeler SET onay_durumu = ?, calisan_id = ? WHERE islem_id = ?", (islem.onay_durumu, islem.calisan_id, islem.islem_id))
            baglanti.execute("UPDATE hayvanlar SET durum = ? WHERE hayvan_id = ?", (hayvan.durum, hayvan.hayvan_id))
        return mesaj

    def sahiplendirme_reddet(self, islem_id, neden=""):
        with self._baglan() as baglanti:
            s = baglanti.execute("SELECT * FROM sahiplendirmeler WHERE islem_id = ?", (islem_id,)).fetchone()
            if not s:
                raise ValueError("Sahiplendirme kaydi bulunamadi.")
        islem = Sahiplendirme(s["hayvan_id"], s["basvuran_id"], s["calisan_id"], s["basvuru_tarihi"], s["onay_durumu"], s["notlar"], s["islem_id"])
        mesaj = islem.reddet(neden)
        with self._baglan() as baglanti:
            baglanti.execute("UPDATE sahiplendirmeler SET onay_durumu = ?, notlar = ? WHERE islem_id = ?", (islem.onay_durumu, islem.notlar, islem.islem_id))
        return mesaj

    def sahiplendirme_sil(self, islem_id):
        with self._baglan() as baglanti:
            baglanti.execute("DELETE FROM sahiplendirmeler WHERE islem_id = ?", (islem_id,))

    def ozet_istatistikler(self):
        with self._baglan() as baglanti:
            return {
                "barinakta": baglanti.execute("SELECT COUNT(*) FROM hayvanlar WHERE durum = 'Barinakta'").fetchone()[0],
                "sahiplendirilen": baglanti.execute("SELECT COUNT(*) FROM hayvanlar WHERE durum = 'Sahiplendirildi'").fetchone()[0],
                "kafes_sayisi": baglanti.execute("SELECT COUNT(*) FROM kafesler").fetchone()[0],
                "calisan_sayisi": baglanti.execute("SELECT COUNT(*) FROM calisanlar").fetchone()[0],
                "bekleyen": baglanti.execute("SELECT COUNT(*) FROM sahiplendirmeler WHERE onay_durumu = 'Beklemede'").fetchone()[0],
            }