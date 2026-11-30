PRAGMA foreign_keys = ON;

-- 1. CALISANLAR (Gorev ve Mezuniyet Bilgisi)
CREATE TABLE IF NOT EXISTS calisanlar (
    calisan_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad        TEXT NOT NULL,
    gorev           TEXT NOT NULL CHECK (gorev IN ('Veteriner Hekim', 'Veteriner Teknikeri', 'Bakici', 'Koordinator')),
    mezuniyet       TEXT NOT NULL,
    telefon         TEXT NOT NULL UNIQUE,
    ise_giris_tarihi TEXT NOT NULL
);

-- 2. KAFESLER (Kafes Sayisi, Turu ve Kapasitesi)
CREATE TABLE IF NOT EXISTS kafesler (
    kafes_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    kafes_no        TEXT NOT NULL UNIQUE,
    uygun_tur       TEXT NOT NULL CHECK (uygun_tur IN ('Kedi', 'Kopek', 'Hamster', 'Kus')),
    kapasite        INTEGER NOT NULL CHECK (kapasite > 0),
    aciklama        TEXT
);

-- 3. HAYVANLAR (Kedi, Kopek, Hamster, Kus + Kafes & Sorumlu Calisan Iliskisi)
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

-- 4. BASVURANLAR
CREATE TABLE IF NOT EXISTS basvuranlar (
    basvuran_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad        TEXT NOT NULL,
    telefon         TEXT NOT NULL UNIQUE,
    eposta          TEXT NOT NULL UNIQUE,
    ev_tipi         TEXT NOT NULL CHECK (ev_tipi IN ('Apartman', 'Bahceli')),
    bahce_var       INTEGER NOT NULL DEFAULT 0 CHECK (bahce_var IN (0, 1)),
    pencere_filesi  INTEGER NOT NULL DEFAULT 0 CHECK (pencere_filesi IN (0, 1)),
    kafes_hazir     INTEGER NOT NULL DEFAULT 0 CHECK (kafes_hazir IN (0, 1))
);

-- 5. SAHIPLENDIRMELER
CREATE TABLE IF NOT EXISTS sahiplendirmeler (
    islem_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    hayvan_id       INTEGER NOT NULL,
    basvuran_id     INTEGER NOT NULL,
    calisan_id      INTEGER,
    basvuru_tarihi  TEXT NOT NULL,
    onay_durumu     TEXT NOT NULL DEFAULT 'Beklemede'
                    CHECK (onay_durumu IN ('Beklemede', 'Onaylandi', 'Reddedildi')),
    notlar          TEXT,
    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(hayvan_id) ON DELETE RESTRICT,
    FOREIGN KEY (basvuran_id) REFERENCES basvuranlar(basvuran_id) ON DELETE RESTRICT,
    FOREIGN KEY (calisan_id) REFERENCES calisanlar(calisan_id) ON DELETE SET NULL
);

-- ORNEK VERILER
INSERT INTO calisanlar (ad_soyad, gorev, mezuniyet, telefon, ise_giris_tarihi) VALUES
    ('Dr. Selin Yilmaz', 'Veteriner Hekim', 'Ankara Univ. Veteriner Fakultesi', '05321002030', '2024-03-15'),
    ('Emre Can', 'Veteriner Teknikeri', 'Ege Univ. Laborant ve Veteriner Saglik', '05332003040', '2025-01-10'),
    ('Zeynep Aydin', 'Bakici', 'Lise Mezunu - Hayvan Bakim Sertifikali', '05343004050', '2025-06-01');

INSERT INTO kafesler (kafes_no, uygun_tur, kapasite, aciklama) VALUES
    ('KD-01', 'Kedi', 4, 'Gunes alan kedi odasi'),
    ('KP-01', 'Kopek', 2, 'Bahceli buyuk kopek alani'),
    ('HM-01', 'Hamster', 6, 'Sessiz kemirgen kafes bolumu'),
    ('KS-01', 'Kus', 5, 'Genis kus kafes alani');

INSERT INTO hayvanlar (ad, tur, yas, cinsiyet, asi_tamam, durum, kafes_id, sorumlu_calisan_id, kisirlastirildi, ev_ici_uyumlu, boyut, egitim_durumu, gece_aktif, konusma_yetenegi, gelis_tarihi) VALUES
    ('Pamuk', 'Kedi', 2, 'Disi', 1, 'Barinakta', 1, 1, 1, 1, NULL, NULL, 0, 0, '2026-10-12'),
    ('Karabas', 'Kopek', 3, 'Erkek', 1, 'Barinakta', 2, 1, 1, 0, 'Buyuk', 'Temel Itaat', 0, 0, '2026-10-20'),
    ('Findik', 'Hamster', 1, 'Erkek', 1, 'Barinakta', 3, 2, 0, 1, NULL, NULL, 1, 0, '2026-11-02'),
    ('Mavis', 'Kus', 1, 'Disi', 1, 'Barinakta', 4, 3, 0, 1, NULL, NULL, 0, 1, '2026-11-10');

INSERT INTO basvuranlar (ad_soyad, telefon, eposta, ev_tipi, bahce_var, pencere_filesi, kafes_hazir) VALUES
    ('Ayse Demir', '05321112233', 'ayse.demir@ornek.com', 'Apartman', 0, 1, 1),
    ('Mehmet Kaya', '05334445566', 'mehmet.kaya@ornek.com', 'Bahceli', 1, 0, 0);