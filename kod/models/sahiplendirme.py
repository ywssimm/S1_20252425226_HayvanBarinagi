from datetime import date


class Sahiplendirme:
    """Hayvan ile basvuran arasindaki sahiplendirme basvurusunu ve onay kurallarini yonetir."""

    GECERLI_ONAY_DURUMLARI = ("Beklemede", "Onaylandi", "Reddedildi")

    def __init__(
        self,
        hayvan_id,
        basvuran_id,
        calisan_id=None,
        basvuru_tarihi=None,
        onay_durumu="Beklemede",
        notlar="",
        islem_id=None,
    ):
        self.islem_id = islem_id
        self.hayvan_id = int(hayvan_id)
        self.basvuran_id = int(basvuran_id)
        self.calisan_id = int(calisan_id) if calisan_id else None
        self.basvuru_tarihi = basvuru_tarihi or date.today().isoformat()
        self.onay_durumu = onay_durumu
        self.notlar = (notlar or "").strip()

    @property
    def onay_durumu(self):
        return self._onay_durumu

    @onay_durumu.setter
    def onay_durumu(self, deger):
        if deger not in self.GECERLI_ONAY_DURUMLARI:
            raise ValueError(f"Onay durumu yalnizca {self.GECERLI_ONAY_DURUMLARI} olabilir.")
        self._onay_durumu = deger

    def onayla(self, hayvan, basvuran, calisan_id=None):
        """Hayvanin turune ozel uygunluk kuralini kontrol edip basvuruyu onaylar."""
        if self.onay_durumu != "Beklemede":
            raise ValueError("Yalnizca 'Beklemede' durumundaki basvurular onaylanabilir.")

        uygun, mesaj = hayvan.sahiplendirmeye_uygun_mu(basvuran)
        if not uygun:
            raise ValueError(mesaj)

        self.onay_durumu = "Onaylandi"
        if calisan_id:
            self.calisan_id = int(calisan_id)
        hayvan.durum = "Sahiplendirildi"
        return "Sahiplendirme basariyla onaylandi."

    def reddet(self, neden=""):
        if self.onay_durumu != "Beklemede":
            raise ValueError("Yalnizca 'Beklemede' durumundaki basvurular reddedilebilir.")

        self.onay_durumu = "Reddedildi"
        if neden and neden.strip():
            ek = f"Red nedeni: {neden.strip()}"
            self.notlar = f"{self.notlar} | {ek}" if self.notlar else ek
        return "Basvuru reddedildi."

    def __str__(self):
        return f"Islem #{self.islem_id} - Hayvan:{self.hayvan_id} / Basvuran:{self.basvuran_id} ({self.onay_durumu})"