from datetime import date


class Hayvan:
    """Barinaktaki tum hayvanlar icin ortak ebeveyn (ust) sinif."""

    GECERLI_TURLER = ("Kedi", "Kopek", "Hamster", "Kus")
    GECERLI_DURUMLAR = ("Barinakta", "Rezerve", "Sahiplendirildi")
    GECERLI_CINSIYETLER = ("Disi", "Erkek")

    def __init__(
        self,
        ad,
        tur,
        yas,
        cinsiyet,
        asi_tamam=False,
        durum="Barinakta",
        kafes_id=None,
        sorumlu_calisan_id=None,
        gelis_tarihi=None,
        hayvan_id=None,
    ):
        self.hayvan_id = hayvan_id
        self.ad = ad
        self.tur = tur
        self.yas = yas
        self.cinsiyet = cinsiyet
        self.asi_tamam = bool(asi_tamam)
        self.durum = durum
        self.kafes_id = kafes_id
        self.sorumlu_calisan_id = sorumlu_calisan_id
        self.gelis_tarihi = gelis_tarihi or date.today().isoformat()

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        if not deger or not str(deger).strip():
            raise ValueError("Hayvan adi bos birakilamaz.")
        self._ad = str(deger).strip()

    @property
    def tur(self):
        return self._tur

    @tur.setter
    def tur(self, deger):
        if deger not in self.GECERLI_TURLER:
            raise ValueError(f"Tur yalnizca {self.GECERLI_TURLER} olabilir.")
        self._tur = deger

    @property
    def yas(self):
        return self._yas

    @yas.setter
    def yas(self, deger):
        try:
            yas_int = int(deger)
        except (TypeError, ValueError):
            raise ValueError("Yas gecerli bir tam sayi olmalidir.")
        if yas_int < 0:
            raise ValueError("Yas 0'dan kucuk olamaz.")
        self._yas = yas_int

    @property
    def cinsiyet(self):
        return self._cinsiyet

    @cinsiyet.setter
    def cinsiyet(self, deger):
        if deger not in self.GECERLI_CINSIYETLER:
            raise ValueError(f"Cinsiyet yalnizca {self.GECERLI_CINSIYETLER} olabilir.")
        self._cinsiyet = deger

    @property
    def durum(self):
        return self._durum

    @durum.setter
    def durum(self, deger):
        if deger not in self.GECERLI_DURUMLAR:
            raise ValueError(f"Durum yalnizca {self.GECERLI_DURUMLAR} olabilir.")
        self._durum = deger

    def sahiplendirmeye_uygun_mu(self, basvuran):
        """Temel sahiplendirme kurallarini kontrol eder."""
        if self.durum != "Barinakta":
            return False, f"{self.ad} su an '{self.durum}' durumunda oldugu icin sahiplendirilemez."
        if not self.asi_tamam:
            return False, f"{self.ad} icin zorunlu asilar tamamlanmadan sahiplendirme yapilamaz."
        return True, "Hayvan sahiplendirmeye uygundur."

    def __str__(self):
        return f"{self.ad} ({self.tur}, {self.yas} yas, Durum: {self.durum})"


class Kedi(Hayvan):
    """Hayvan sinifindan kalitim alan Kedi sinifi."""

    def __init__(
        self,
        ad,
        yas,
        cinsiyet,
        asi_tamam=False,
        durum="Barinakta",
        kafes_id=None,
        sorumlu_calisan_id=None,
        kisirlastirildi=False,
        ev_ici_uyumlu=True,
        gelis_tarihi=None,
        hayvan_id=None,
    ):
        super().__init__(
            ad, "Kedi", yas, cinsiyet, asi_tamam, durum,
            kafes_id, sorumlu_calisan_id, gelis_tarihi, hayvan_id,
        )
        self.kisirlastirildi = bool(kisirlastirildi)
        self.ev_ici_uyumlu = bool(ev_ici_uyumlu)

    def sahiplendirmeye_uygun_mu(self, basvuran):
        uygun, mesaj = super().sahiplendirmeye_uygun_mu(basvuran)
        if not uygun:
            return False, mesaj
        if basvuran.ev_tipi == "Apartman" and not basvuran.pencere_filesi:
            return False, "Apartman dairesinde kedi sahiplenmek icin pencere filesi gereklidir."
        return True, "Kedi sahiplendirmeye uygundur."


class Kopek(Hayvan):
    """Hayvan sinifindan kalitim alan Kopek sinifi."""

    GECERLI_BOYUTLAR = ("Kucuk", "Orta", "Buyuk")

    def __init__(
        self,
        ad,
        yas,
        cinsiyet,
        boyut="Orta",
        egitim_durumu="Yok",
        asi_tamam=False,
        durum="Barinakta",
        kafes_id=None,
        sorumlu_calisan_id=None,
        gelis_tarihi=None,
        hayvan_id=None,
    ):
        super().__init__(
            ad, "Kopek", yas, cinsiyet, asi_tamam, durum,
            kafes_id, sorumlu_calisan_id, gelis_tarihi, hayvan_id,
        )
        self.boyut = boyut
        self.egitim_durumu = egitim_durumu or "Yok"

    @property
    def boyut(self):
        return self._boyut

    @boyut.setter
    def boyut(self, deger):
        if deger not in self.GECERLI_BOYUTLAR:
            raise ValueError(f"Boyut yalnizca {self.GECERLI_BOYUTLAR} olabilir.")
        self._boyut = deger

    def sahiplendirmeye_uygun_mu(self, basvuran):
        uygun, mesaj = super().sahiplendirmeye_uygun_mu(basvuran)
        if not uygun:
            return False, mesaj
        if self.boyut == "Buyuk" and not basvuran.bahce_var:
            return False, "Buyuk irk kopekler icin bahceli ev gereklidir."
        return True, "Kopek sahiplendirmeye uygundur."


class Hamster(Hayvan):
    """Hayvan sinifindan kalitim alan Hamster sinifi."""

    def __init__(
        self,
        ad,
        yas,
        cinsiyet,
        asi_tamam=True,
        durum="Barinakta",
        kafes_id=None,
        sorumlu_calisan_id=None,
        gece_aktif=True,
        gelis_tarihi=None,
        hayvan_id=None,
    ):
        super().__init__(
            ad, "Hamster", yas, cinsiyet, asi_tamam, durum,
            kafes_id, sorumlu_calisan_id, gelis_tarihi, hayvan_id,
        )
        self.gece_aktif = bool(gece_aktif)

    def sahiplendirmeye_uygun_mu(self, basvuran):
        uygun, mesaj = super().sahiplendirmeye_uygun_mu(basvuran)
        if not uygun:
            return False, mesaj
        if not basvuran.kafes_hazir:
            return False, "Hamster sahiplenmek icin uygun ev kafesi hazir olmalidir."
        return True, "Hamster sahiplendirmeye uygundur."


class Kus(Hayvan):
    """Hayvan sinifindan kalitim alan Kus sinifi."""

    def __init__(
        self,
        ad,
        yas,
        cinsiyet,
        asi_tamam=True,
        durum="Barinakta",
        kafes_id=None,
        sorumlu_calisan_id=None,
        konusma_yetenegi=False,
        gelis_tarihi=None,
        hayvan_id=None,
    ):
        super().__init__(
            ad, "Kus", yas, cinsiyet, asi_tamam, durum,
            kafes_id, sorumlu_calisan_id, gelis_tarihi, hayvan_id,
        )
        self.konusma_yetenegi = bool(konusma_yetenegi)

    def sahiplendirmeye_uygun_mu(self, basvuran):
        uygun, mesaj = super().sahiplendirmeye_uygun_mu(basvuran)
        if not uygun:
            return False, mesaj
        if not basvuran.kafes_hazir:
            return False, "Kus sahiplenmek icin uygun ev kafesi hazir olmalidir."
        return True, "Kus sahiplendirmeye uygundur."