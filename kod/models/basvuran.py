class Basvuran:
    """Hayvan sahiplenmek icin basvuran kisiyi temsil eden sinif."""

    GECERLI_EV_TIPLERI = ("Apartman", "Bahceli")

    def __init__(
        self,
        ad_soyad,
        telefon,
        eposta,
        ev_tipi="Apartman",
        bahce_var=False,
        pencere_filesi=False,
        kafes_hazir=False,
        basvuran_id=None,
    ):
        self.basvuran_id = basvuran_id
        self.ad_soyad = ad_soyad
        self.telefon = telefon
        self.eposta = eposta
        self.ev_tipi = ev_tipi
        self.bahce_var = bool(bahce_var)
        self.pencere_filesi = bool(pencere_filesi)
        self.kafes_hazir = bool(kafes_hazir)

    @property
    def ad_soyad(self):
        return self._ad_soyad

    @ad_soyad.setter
    def ad_soyad(self, deger):
        if not deger or len(str(deger).strip()) < 3:
            raise ValueError("Ad soyad en az 3 karakter olmalidir.")
        self._ad_soyad = str(deger).strip()

    @property
    def telefon(self):
        return self._telefon

    @telefon.setter
    def telefon(self, deger):
        temiz = str(deger).strip().replace(" ", "").replace("-", "")
        if not temiz.isdigit() or len(temiz) not in (10, 11):
            raise ValueError("Telefon numarasi 10 veya 11 haneli rakamlardan olusmalidir.")
        self._telefon = temiz

    @property
    def eposta(self):
        return self._eposta

    @eposta.setter
    def eposta(self, deger):
        temiz = str(deger).strip()
        if "@" not in temiz or "." not in temiz.split("@")[-1]:
            raise ValueError("Gecerli bir e-posta adresi giriniz.")
        self._eposta = temiz

    @property
    def ev_tipi(self):
        return self._ev_tipi

    @ev_tipi.setter
    def ev_tipi(self, deger):
        if deger not in self.GECERLI_EV_TIPLERI:
            raise ValueError(f"Ev tipi yalnizca {self.GECERLI_EV_TIPLERI} olabilir.")
        self._ev_tipi = deger

    def __str__(self):
        return f"{self.ad_soyad} ({self.ev_tipi}, Tel: {self.telefon})"