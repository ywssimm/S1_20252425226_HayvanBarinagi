class Kafes:
    """Barinaktaki kafeslerin turunu, kapasitesini ve doluluk durumunu yonetir."""

    GECERLI_TURLER = ("Kedi", "Kopek", "Hamster", "Kus")

    def __init__(
        self,
        kafes_no,
        uygun_tur,
        kapasite,
        aciklama="",
        mevcut_hayvan=0,
        kafes_id=None,
    ):
        self.kafes_id = kafes_id
        self.kafes_no = kafes_no
        self.uygun_tur = uygun_tur
        self.kapasite = kapasite
        self.aciklama = (aciklama or "").strip()
        self.mevcut_hayvan = mevcut_hayvan

    @property
    def kafes_no(self):
        return self._kafes_no

    @kafes_no.setter
    def kafes_no(self, deger):
        if not deger or not str(deger).strip():
            raise ValueError("Kafes numarasi bos birakilamaz.")
        self._kafes_no = str(deger).strip().upper()

    @property
    def uygun_tur(self):
        return self._uygun_tur

    @uygun_tur.setter
    def uygun_tur(self, deger):
        if deger not in self.GECERLI_TURLER:
            raise ValueError(f"Uygun tur yalnizca {self.GECERLI_TURLER} olabilir.")
        self._uygun_tur = deger

    @property
    def kapasite(self):
        return self._kapasite

    @kapasite.setter
    def kapasite(self, deger):
        try:
            kap = int(deger)
        except (TypeError, ValueError):
            raise ValueError("Kapasite gecerli bir tam sayi olmalidir.")
        if kap <= 0:
            raise ValueError("Kafes kapasitesi 0'dan buyuk olmalidir.")
        self._kapasite = kap

    @property
    def mevcut_hayvan(self):
        return self._mevcut_hayvan

    @mevcut_hayvan.setter
    def mevcut_hayvan(self, deger):
        sayi = int(deger)
        if sayi < 0:
            raise ValueError("Mevcut hayvan sayisi negatif olamaz.")
        self._mevcut_hayvan = sayi

    @property
    def bos_yer(self):
        return max(0, self.kapasite - self.mevcut_hayvan)

    def hayvan_alabilir_mi(self, hayvan_turu):
        if hayvan_turu != self.uygun_tur:
            return False, f"{self.kafes_no} kafesi yalnizca '{self.uygun_tur}' turu icindir."
        if self.mevcut_hayvan >= self.kapasite:
            return False, f"{self.kafes_no} kafesi dolu ({self.mevcut_hayvan}/{self.kapasite})."
        return True, "Kafeste uygun yer var."

    def __str__(self):
        return f"{self.kafes_no} ({self.uygun_tur}) - Doluluk: {self.mevcut_hayvan}/{self.kapasite}"