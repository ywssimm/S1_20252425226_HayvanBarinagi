from datetime import date


class Calisan:
    """Barinak calisanlarini, gorevlerini ve mezuniyet bilgilerini tutar."""

    GECERLI_GOREVLER = ("Veteriner Hekim", "Veteriner Teknikeri", "Bakici", "Koordinator")

    def __init__(
        self,
        ad_soyad,
        gorev,
        mezuniyet,
        telefon,
        ise_giris_tarihi=None,
        calisan_id=None,
    ):
        self.calisan_id = calisan_id
        self.ad_soyad = ad_soyad
        self.gorev = gorev
        self.mezuniyet = mezuniyet
        self.telefon = telefon
        self.ise_giris_tarihi = ise_giris_tarihi or date.today().isoformat()

    @property
    def ad_soyad(self):
        return self._ad_soyad

    @ad_soyad.setter
    def ad_soyad(self, deger):
        if not deger or len(str(deger).strip()) < 3:
            raise ValueError("Calisan ad soyad en az 3 karakter olmalidir.")
        self._ad_soyad = str(deger).strip()

    @property
    def gorev(self):
        return self._gorev

    @gorev.setter
    def gorev(self, deger):
        if deger not in self.GECERLI_GOREVLER:
            raise ValueError(f"Gorev yalnizca {self.GECERLI_GOREVLER} olabilir.")
        self._gorev = deger

    @property
    def mezuniyet(self):
        return self._mezuniyet

    @mezuniyet.setter
    def mezuniyet(self, deger):
        if not deger or len(str(deger).strip()) < 2:
            raise ValueError("Mezuniyet bilgisi bos birakilamaz.")
        self._mezuniyet = str(deger).strip()

    @property
    def telefon(self):
        return self._telefon

    @telefon.setter
    def telefon(self, deger):
        temiz = str(deger).strip().replace(" ", "").replace("-", "")
        if not temiz.isdigit() or len(temiz) not in (10, 11):
            raise ValueError("Telefon numarasi 10 veya 11 haneli rakamlardan olusmalidir.")
        self._telefon = temiz

    def saglik_yetkisi_var_mi(self):
        return self.gorev in ("Veteriner Hekim", "Veteriner Teknikeri")

    def __str__(self):
        return f"{self.ad_soyad} - {self.gorev} ({self.mezuniyet})"