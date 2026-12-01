PRAGMA foreign_keys = ON;

-- 1. TABLO OLUSTURMA (CREATE TABLE)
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

-- 2. ORNEK VERILER (INSERT)
INSERT INTO calisanlar (ad_soyad, gorev, mezuniyet, telefon, ise_giris_tarihi) VALUES
    ('Yeşim Ak', 'Veteriner Hekim', 'Dokuz Eylül Üniv. Veteriner Fakültesi', '05321002030', '2024-03-15'),
    ('Aybüke Gözde Aydın', 'Veteriner Teknikeri', 'Ege Üniv. Laborant ve Veteriner Sağlık', '05332003040', '2025-01-10'),
    ('Kemal Arda Günercan', 'Bakici', 'Lise Mezunu - Hayvan Bakım Sertifikalı', '05343004050', '2025-06-01');

INSERT INTO kafesler (kafes_no, uygun_tur, kapasite, aciklama) VALUES
    ('KD-01', 'Kedi', 5, 'Güneş alan kedi odası'),
    ('KP-01', 'Kopek', 4, 'Bahçeli büyük köpek alanı'),
    ('HM-01', 'Hamster', 6, 'Sessiz kemirgen kafes bölümü'),
    ('KS-01', 'Kus', 5, 'Geniş kuş kafes alanı');

INSERT INTO hayvanlar (ad, tur, yas, cinsiyet, asi_tamam, durum, kafes_id, sorumlu_calisan_id, kisirlastirildi, ev_ici_uyumlu, boyut, egitim_durumu, gece_aktif, konusma_yetenegi, gelis_tarihi) VALUES
    ('Dişsiz', 'Kedi', 2, 'Erkek', 1, 'Barinakta', 1, 1, 1, 1, NULL, NULL, 0, 0, '2026-10-12'),
    ('Hera', 'Kedi', 1, 'Disi', 1, 'Barinakta', 1, 1, 1, 1, NULL, NULL, 0, 0, '2026-10-15'),
    ('Pizza', 'Kedi', 3, 'Disi', 1, 'Barinakta', 1, 2, 1, 1, NULL, NULL, 0, 0, '2026-10-18'),
    ('Rex', 'Kopek', 3, 'Erkek', 1, 'Barinakta', 2, 1, 1, 0, 'Buyuk', 'Temel İtaat', 0, 0, '2026-10-20'),
    ('Vegas', 'Kopek', 2, 'Disi', 1, 'Barinakta', 2, 2, 1, 0, 'Orta', 'Temel İtaat', 0, 0, '2026-10-24'),
    ('Gümüş', 'Kopek', 4, 'Erkek', 1, 'Barinakta', 2, 3, 1, 0, 'Buyuk', 'İleri İtaat', 0, 0, '2026-10-28'),
    ('Limon', 'Kus', 1, 'Disi', 1, 'Barinakta', 4, 3, 0, 1, NULL, NULL, 0, 1, '2026-11-01'),
    ('Erik', 'Kus', 2, 'Erkek', 1, 'Barinakta', 4, 3, 0, 1, NULL, NULL, 0, 0, '2026-11-04'),
    ('Mango', 'Kus', 1, 'Disi', 1, 'Barinakta', 4, 2, 0, 1, NULL, NULL, 0, 1, '2026-11-08'),
    ('Fındık', 'Hamster', 1, 'Erkek', 1, 'Barinakta', 3, 2, 0, 1, NULL, NULL, 1, 0, '2026-11-10');

INSERT INTO basvuranlar (ad_soyad, telefon, eposta, ev_tipi, bahce_var, pencere_filesi, kafes_hazir) VALUES
    ('Alya Demir', '05321112233', 'alya.demir@ornek.com', 'Apartman', 0, 1, 1),
    ('Gülçin Kaya', '05334445566', 'gulcin.kaya@ornek.com', 'Bahceli', 1, 1, 0),
    ('Mustafa Güleç', '05345556677', 'mustafa.gulec@ornek.com', 'Bahceli', 1, 0, 1);

-- 3. UYGULAMANIN KULLANDIGI TEMEL SORGULAR (CRUD & JOIN)
-- Kafes doluluk sayisiyla listeleme:
SELECT k.kafes_no, k.uygun_tur, k.kapasite,
       COUNT(CASE WHEN h.durum != 'Sahiplendirildi' THEN 1 END) AS mevcut_hayvan
FROM kafesler k
LEFT JOIN hayvanlar h ON k.kafes_id = h.kafes_id
GROUP BY k.kafes_id;

-- Hayvanlari kafes ve sorumlu calisan bilgisiyle listeleme:
SELECT h.hayvan_id, h.ad, h.tur, h.durum, k.kafes_no, c.ad_soyad AS sorumlu_calisan
FROM hayvanlar h
LEFT JOIN kafesler k ON h.kafes_id = k.kafes_id
LEFT JOIN calisanlar c ON h.sorumlu_calisan_id = c.calisan_id
ORDER BY h.hayvan_id DESC;

-- Sahiplendirmeleri JOIN ile listeleme:
SELECT s.islem_id, h.ad AS hayvan_adi, b.ad_soyad AS basvuran_adi,
       c.ad_soyad AS onaylayan_calisan, s.onay_durumu
FROM sahiplendirmeler s
JOIN hayvanlar h ON s.hayvan_id = h.hayvan_id
JOIN basvuranlar b ON s.basvuran_id = b.basvuran_id
LEFT JOIN calisanlar c ON s.calisan_id = c.calisan_id;