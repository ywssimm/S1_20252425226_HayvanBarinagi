import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from models.basvuran import Basvuran
from models.calisan import Calisan
from models.hayvan import Hamster, Kedi, Kopek, Kus
from models.kafes import Kafes
from models.sahiplendirme import Sahiplendirme

ctk.set_appearance_mode("light")


class AnaPencere(ctk.CTk):
    """Hayvan Barinagi Sahiplendirme Sistemi 5 sekmeli CustomTkinter arayuzu."""

    PEMBE_ARKA = "#FAF1F4"
    PEMBE_KART = "#FFFFFF"
    PEMBE_ANA = "#B86B82"
    PEMBE_KOYU = "#9E4F69"
    PEMBE_ACIK = "#F4E4EA"
    PEMBE_KENAR = "#E6C7D2"
    YAZI_KOYU = "#3B1D26"

    def __init__(self, veritabani):
        super().__init__()
        self.vt = veritabani
        self.title("Hayvan Barinagi Sahiplendirme ve Yonetim Sistemi")
        self.geometry("1260x760")
        self.minsize(1100, 680)
        self.configure(fg_color=self.PEMBE_ARKA)

        self.secili_hayvan_id = None
        self.secili_kafes_id = None
        self.secili_calisan_id = None
        self.secili_basvuran_id = None
        self.secili_islem_id = None

        self._kafes_harita = {}
        self._calisan_harita = {}
        self._sahiplendirme_hayvan_harita = {}
        self._sahiplendirme_basvuran_harita = {}

        self._tablo_stili_ayarla()
        self._ust_panel_olustur()
        self._sekmeleri_olustur()
        self.tum_verileri_yenile()

    def _tablo_stili_ayarla(self):
        stil = ttk.Style(self)
        stil.theme_use("clam")
        stil.configure(
            "Treeview",
            rowheight=28,
            font=("Segoe UI", 10),
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground=self.YAZI_KOYU,
            borderwidth=0,
        )
        stil.map(
            "Treeview",
            background=[("selected", "#E8C6D1")],
            foreground=[("selected", self.YAZI_KOYU)],
        )
        stil.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background=self.PEMBE_ANA,
            foreground="white",
            relief="flat",
        )
        stil.map("Treeview.Heading", background=[("active", self.PEMBE_KOYU)])

    def _ust_panel_olustur(self):
        ust = ctk.CTkFrame(self, fg_color=self.PEMBE_ANA, corner_radius=0, height=56)
        ust.pack(fill="x")
        ctk.CTkLabel(
            ust,
            text="Hayvan Barinagi Sahiplendirme ve Yonetim Sistemi",
            font=("Segoe UI", 20, "bold"),
            text_color="white",
        ).pack(side="left", padx=20, pady=12)

        ozet_cerceve = ctk.CTkFrame(self, fg_color="transparent")
        ozet_cerceve.pack(fill="x", padx=16, pady=(10, 4))

        self.ozet_etiketleri = {}
        kartlar = [
            ("barinakta", "Barinaktaki Hayvan", "#B86B82"),
            ("sahiplendirilen", "Sahiplendirilen", "#8F4A62"),
            ("kafes_sayisi", "Toplam Kafes", "#C46D85"),
            ("calisan_sayisi", "Calisan Sayisi", "#7D4E6D"),
            ("bekleyen", "Bekleyen Basvuru", "#C97A63"),
        ]
        for anahtar, baslik, renk in kartlar:
            kart = ctk.CTkFrame(
                ozet_cerceve,
                fg_color="#FFF9FB",
                border_color=self.PEMBE_KENAR,
                border_width=1,
                corner_radius=12,
            )
            kart.pack(side="left", expand=True, fill="x", padx=5)
            ctk.CTkLabel(kart, text=baslik, font=("Segoe UI", 12), text_color="#6B4854").pack(
                anchor="w", padx=14, pady=(8, 0)
            )
            deger_lbl = ctk.CTkLabel(kart, text="0", font=("Segoe UI", 22, "bold"), text_color=renk)
            deger_lbl.pack(anchor="w", padx=14, pady=(0, 8))
            self.ozet_etiketleri[anahtar] = deger_lbl

    def _sekmeleri_olustur(self):
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=self.PEMBE_ARKA,
            segmented_button_fg_color="#EEDAE1",
            segmented_button_selected_color=self.PEMBE_ANA,
            segmented_button_selected_hover_color=self.PEMBE_KOYU,
            segmented_button_unselected_color="#EEDAE1",
            segmented_button_unselected_hover_color="#E5C5D0",
            text_color="#4A2230",
            corner_radius=12,
        )
        self.tabview.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        self.sekme_hayvan = self.tabview.add("1. Hayvanlar")
        self.sekme_kafes = self.tabview.add("2. Kafesler")
        self.sekme_calisan = self.tabview.add("3. Calisanlar")
        self.sekme_basvuran = self.tabview.add("4. Basvuranlar")
        self.sekme_sahiplendirme = self.tabview.add("5. Sahiplendirme")

        self._hayvan_sekmesi_kur()
        self._kafes_sekmesi_kur()
        self._calisan_sekmesi_kur()
        self._basvuran_sekmesi_kur()
        self._sahiplendirme_sekmesi_kur()

    def _buton_grubu_ekle(self, parent, ekle_cmd, guncelle_cmd, sil_cmd, temizle_cmd):
        cerceve = ctk.CTkFrame(parent, fg_color="transparent")
        cerceve.pack(fill="x", padx=12, pady=(10, 12))
        ctk.CTkButton(cerceve, text="Ekle", fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, command=ekle_cmd, width=72).pack(side="left", expand=True, padx=2)
        ctk.CTkButton(cerceve, text="Guncelle", fg_color=self.PEMBE_ACIK, hover_color=self.PEMBE_KENAR, text_color=self.YAZI_KOYU, command=guncelle_cmd, width=72).pack(side="left", expand=True, padx=2)
        ctk.CTkButton(cerceve, text="Sil", fg_color=self.PEMBE_ACIK, hover_color=self.PEMBE_KENAR, text_color=self.YAZI_KOYU, command=sil_cmd, width=60).pack(side="left", expand=True, padx=2)
        ctk.CTkButton(cerceve, text="Temizle", fg_color=self.PEMBE_ACIK, hover_color=self.PEMBE_KENAR, text_color=self.YAZI_KOYU, command=temizle_cmd, width=72).pack(side="left", expand=True, padx=2)

    def _alan_ekle(self, parent, etiket, widget_tipi, degisken, secenekler=None, komut=None):
        satir = ctk.CTkFrame(parent, fg_color="transparent")
        satir.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(satir, text=etiket, width=95, anchor="w", text_color=self.YAZI_KOYU).pack(side="left")
        if widget_tipi == "entry":
            w = ctk.CTkEntry(satir, textvariable=degisken, border_color=self.PEMBE_KENAR, fg_color="#FFFDFD", text_color=self.YAZI_KOYU)
        else:
            w = ctk.CTkOptionMenu(
                satir,
                variable=degisken,
                values=secenekler or ["Yok"],
                command=komut,
                fg_color=self.PEMBE_ACIK,
                button_color=self.PEMBE_ANA,
                button_hover_color=self.PEMBE_KOYU,
                text_color=self.YAZI_KOYU,
                dropdown_fg_color="#FFFFFF",
                dropdown_text_color=self.YAZI_KOYU,
            )
        w.pack(side="right", fill="x", expand=True)
        return w

    def _tablo_olustur(self, parent, sutunlar, basliklar):
        cerceve = ctk.CTkFrame(parent, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=12)
        cerceve.pack(fill="both", expand=True)
        tablo = ttk.Treeview(cerceve, columns=sutunlar, show="headings")
        for s, b, g, orta in basliklar:
            tablo.heading(s, text=b)
            tablo.column(s, width=g, anchor="center" if orta else "w")
        kaydir = ttk.Scrollbar(cerceve, orient="vertical", command=tablo.yview)
        tablo.configure(yscrollcommand=kaydir.set)
        tablo.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        kaydir.pack(side="right", fill="y", padx=(0, 6), pady=8)
        return tablo

    # ==================== 1. HAYVANLAR SEKMESI ====================
    def _hayvan_sekmesi_kur(self):
        sol = ctk.CTkFrame(self.sekme_hayvan, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=12, width=340)
        sol.pack(side="left", fill="y", padx=(4, 8), pady=6)
        sol.pack_propagate(False)

        ctk.CTkLabel(sol, text="Hayvan Bilgileri", font=("Segoe UI", 14, "bold"), text_color=self.PEMBE_KOYU).pack(anchor="w", padx=12, pady=(10, 6))

        self.h_ad = tk.StringVar()
        self.h_tur = tk.StringVar(value="Kedi")
        self.h_yas = tk.StringVar(value="1")
        self.h_cinsiyet = tk.StringVar(value="Disi")
        self.h_durum = tk.StringVar(value="Barinakta")
        self.h_kafes = tk.StringVar(value="Yok")
        self.h_calisan = tk.StringVar(value="Yok")
        self.h_asi = tk.BooleanVar(value=True)
        self.h_kisir = tk.BooleanVar(value=False)
        self.h_ev_ici = tk.BooleanVar(value=True)
        self.h_boyut = tk.StringVar(value="Orta")
        self.h_egitim = tk.StringVar(value="Yok")
        self.h_gece = tk.BooleanVar(value=True)
        self.h_konusma = tk.BooleanVar(value=False)

        self._alan_ekle(sol, "Ad:", "entry", self.h_ad)
        self._alan_ekle(sol, "Tur:", "menu", self.h_tur, ["Kedi", "Kopek", "Hamster", "Kus"], komut=lambda _v: self._tur_ozel_alanlari_guncelle())
        self._alan_ekle(sol, "Yas:", "entry", self.h_yas)
        self._alan_ekle(sol, "Cinsiyet:", "menu", self.h_cinsiyet, ["Disi", "Erkek"])
        self._alan_ekle(sol, "Durum:", "menu", self.h_durum, ["Barinakta", "Rezerve", "Sahiplendirildi"])
        self.h_kafes_cb = self._alan_ekle(sol, "Kafes:", "menu", self.h_kafes, ["Yok"])
        self.h_calisan_cb = self._alan_ekle(sol, "Sorumlu:", "menu", self.h_calisan, ["Yok"])

        ctk.CTkCheckBox(sol, text="Zorunlu Asilar Tamam", variable=self.h_asi, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=12, pady=6)

        self.tur_ozel_frame = ctk.CTkFrame(sol, fg_color="#FFF7FA", border_color=self.PEMBE_KENAR, border_width=1, corner_radius=8)
        self.tur_ozel_frame.pack(fill="x", padx=12, pady=4)
        self._tur_ozel_alanlari_guncelle()

        self._buton_grubu_ekle(sol, self._hayvan_ekle, self._hayvan_guncelle, self._hayvan_sil, self._hayvan_form_temizle)

        sag = ctk.CTkFrame(self.sekme_hayvan, fg_color="transparent")
        sag.pack(side="right", fill="both", expand=True, padx=(4, 4), pady=6)

        filtre = ctk.CTkFrame(sag, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=10)
        filtre.pack(fill="x", pady=(0, 8))
        self.f_tur = tk.StringVar(value="Tumu")
        self.f_durum = tk.StringVar(value="Tumu")
        ctk.CTkLabel(filtre, text="Tur Filtresi:", text_color=self.YAZI_KOYU).pack(side="left", padx=(12, 6), pady=8)
        ctk.CTkOptionMenu(filtre, variable=self.f_tur, values=["Tumu", "Kedi", "Kopek", "Hamster", "Kus"], command=lambda _v: self._hayvanlari_tabloya_yukle(), fg_color=self.PEMBE_ACIK, button_color=self.PEMBE_ANA, text_color=self.YAZI_KOYU, width=120).pack(side="left", padx=4)
        ctk.CTkLabel(filtre, text="Durum:", text_color=self.YAZI_KOYU).pack(side="left", padx=(14, 6))
        ctk.CTkOptionMenu(filtre, variable=self.f_durum, values=["Tumu", "Barinakta", "Rezerve", "Sahiplendirildi"], command=lambda _v: self._hayvanlari_tabloya_yukle(), fg_color=self.PEMBE_ACIK, button_color=self.PEMBE_ANA, text_color=self.YAZI_KOYU, width=140).pack(side="left", padx=4)

        self.hayvan_tablo = self._tablo_olustur(
            sag,
            ("id", "ad", "tur", "yas", "cinsiyet", "asi", "durum", "kafes", "calisan"),
            [("id", "ID", 45, True), ("ad", "Ad", 100, False), ("tur", "Tur", 75, False), ("yas", "Yas", 45, True), ("cinsiyet", "Cinsiyet", 70, False), ("asi", "Asi", 65, True), ("durum", "Durum", 105, False), ("kafes", "Kafes", 75, False), ("calisan", "Sorumlu Calisan", 150, False)],
        )
        self.hayvan_tablo.bind("<<TreeviewSelect>>", self._hayvan_secildi)

    def _tur_ozel_alanlari_guncelle(self):
        for w in self.tur_ozel_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.tur_ozel_frame, text="Ture Ozel Ozellikler", font=("Segoe UI", 11, "bold"), text_color=self.PEMBE_KOYU).pack(anchor="w", padx=10, pady=(6, 4))
        tur = self.h_tur.get()
        if tur == "Kedi":
            ctk.CTkCheckBox(self.tur_ozel_frame, text="Kisirlastirildi", variable=self.h_kisir, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=10, pady=3)
            ctk.CTkCheckBox(self.tur_ozel_frame, text="Ev Ici Uyumlu", variable=self.h_ev_ici, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=10, pady=(3, 8))
        elif tur == "Kopek":
            self._alan_ekle(self.tur_ozel_frame, "Boyut:", "menu", self.h_boyut, ["Kucuk", "Orta", "Buyuk"])
            self._alan_ekle(self.tur_ozel_frame, "Egitim:", "entry", self.h_egitim)
        elif tur == "Hamster":
            ctk.CTkCheckBox(self.tur_ozel_frame, text="Gece Aktif", variable=self.h_gece, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=10, pady=(3, 8))
        elif tur == "Kus":
            ctk.CTkCheckBox(self.tur_ozel_frame, text="Konusma Yetenegi Var", variable=self.h_konusma, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=10, pady=(3, 8))

    def _formdan_hayvan_nesnesi(self, hayvan_id=None):
        tur = self.h_tur.get()
        ortak = dict(
            ad=self.h_ad.get(), yas=self.h_yas.get(), cinsiyet=self.h_cinsiyet.get(),
            asi_tamam=self.h_asi.get(), durum=self.h_durum.get(),
            kafes_id=self._kafes_harita.get(self.h_kafes.get()),
            sorumlu_calisan_id=self._calisan_harita.get(self.h_calisan.get()),
            hayvan_id=hayvan_id,
        )
        if tur == "Kedi":
            return Kedi(**ortak, kisirlastirildi=self.h_kisir.get(), ev_ici_uyumlu=self.h_ev_ici.get())
        if tur == "Kopek":
            return Kopek(**ortak, boyut=self.h_boyut.get(), egitim_durumu=self.h_egitim.get())
        if tur == "Hamster":
            return Hamster(**ortak, gece_aktif=self.h_gece.get())
        return Kus(**ortak, konusma_yetenegi=self.h_konusma.get())

    def _hayvan_ekle(self):
        try:
            h = self._formdan_hayvan_nesnesi()
            self.vt.hayvan_ekle(h)
            self._hayvan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", f"{h.ad} barinak envanterine eklendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _hayvan_guncelle(self):
        if not self.secili_hayvan_id:
            messagebox.showwarning("Uyari", "Guncellemek icin tablodan bir hayvan secin.")
            return
        try:
            h = self._formdan_hayvan_nesnesi(hayvan_id=self.secili_hayvan_id)
            self.vt.hayvan_guncelle(h)
            self._hayvan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Hayvan kaydi guncellendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _hayvan_sil(self):
        if not self.secili_hayvan_id:
            messagebox.showwarning("Uyari", "Silmek icin tablodan bir hayvan secin.")
            return
        if messagebox.askyesno("Onay", "Secili hayvan kaydini silmek istiyor musunuz?"):
            try:
                self.vt.hayvan_sil(self.secili_hayvan_id)
                self._hayvan_form_temizle()
                self.tum_verileri_yenile()
                messagebox.showinfo("Basarili", "Hayvan kaydi silindi.")
            except sqlite3.IntegrityError:
                messagebox.showerror("Hata", "Bu hayvanin sahiplendirme kaydi oldugu icin silinemez.")

    def _hayvan_secildi(self, _e):
        secim = self.hayvan_tablo.selection()
        if not secim:
            return
        h = self.vt.hayvan_getir(int(self.hayvan_tablo.item(secim[0])["values"][0]))
        if not h:
            return
        self.secili_hayvan_id = h.hayvan_id
        self.h_ad.set(h.ad)
        self.h_tur.set(h.tur)
        self._tur_ozel_alanlari_guncelle()
        self.h_yas.set(str(h.yas))
        self.h_cinsiyet.set(h.cinsiyet)
        self.h_durum.set(h.durum)
        self.h_asi.set(h.asi_tamam)
        self.h_kafes.set(next((k for k, v in self._kafes_harita.items() if v == h.kafes_id), "Yok"))
        self.h_calisan.set(next((k for k, v in self._calisan_harita.items() if v == h.sorumlu_calisan_id), "Yok"))
        if isinstance(h, Kedi):
            self.h_kisir.set(h.kisirlastirildi)
            self.h_ev_ici.set(h.ev_ici_uyumlu)
        elif isinstance(h, Kopek):
            self.h_boyut.set(h.boyut)
            self.h_egitim.set(h.egitim_durumu)
        elif isinstance(h, Hamster):
            self.h_gece.set(h.gece_aktif)
        elif isinstance(h, Kus):
            self.h_konusma.set(h.konusma_yetenegi)

    def _hayvan_form_temizle(self):
        self.secili_hayvan_id = None
        self.h_ad.set("")
        self.h_tur.set("Kedi")
        self.h_yas.set("1")
        self.h_cinsiyet.set("Disi")
        self.h_durum.set("Barinakta")
        self.h_asi.set(True)
        self.h_kafes.set("Yok")
        self.h_calisan.set("Yok")
        self._tur_ozel_alanlari_guncelle()

    # ==================== 2. KAFESLER SEKMESI ====================
    def _kafes_sekmesi_kur(self):
        sol = ctk.CTkFrame(self.sekme_kafes, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=12, width=340)
        sol.pack(side="left", fill="y", padx=(4, 8), pady=6)
        sol.pack_propagate(False)
        ctk.CTkLabel(sol, text="Kafes Bilgileri", font=("Segoe UI", 14, "bold"), text_color=self.PEMBE_KOYU).pack(anchor="w", padx=12, pady=(10, 6))

        self.k_no = tk.StringVar()
        self.k_tur = tk.StringVar(value="Kedi")
        self.k_kapasite = tk.StringVar(value="4")
        self.k_aciklama = tk.StringVar()

        self._alan_ekle(sol, "Kafes No:", "entry", self.k_no)
        self._alan_ekle(sol, "Uygun Tur:", "menu", self.k_tur, ["Kedi", "Kopek", "Hamster", "Kus"])
        self._alan_ekle(sol, "Kapasite:", "entry", self.k_kapasite)
        self._alan_ekle(sol, "Aciklama:", "entry", self.k_aciklama)
        self._buton_grubu_ekle(sol, self._kafes_ekle, self._kafes_guncelle, self._kafes_sil, self._kafes_form_temizle)

        sag = ctk.CTkFrame(self.sekme_kafes, fg_color="transparent")
        sag.pack(side="right", fill="both", expand=True, padx=(4, 4), pady=6)
        self.kafes_tablo = self._tablo_olustur(
            sag,
            ("id", "no", "tur", "doluluk", "bos", "aciklama"),
            [("id", "ID", 45, True), ("no", "Kafes No", 95, False), ("tur", "Uygun Tur", 95, False), ("doluluk", "Mevcut / Kapasite", 130, True), ("bos", "Bos Yer", 80, True), ("aciklama", "Aciklama", 280, False)],
        )
        self.kafes_tablo.bind("<<TreeviewSelect>>", self._kafes_secildi)

    def _kafes_ekle(self):
        try:
            k = Kafes(self.k_no.get(), self.k_tur.get(), self.k_kapasite.get(), self.k_aciklama.get())
            self.vt.kafes_ekle(k)
            self._kafes_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", f"{k.kafes_no} kafesi eklendi.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Hata", "Bu kafes numarasi zaten kayitli.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _kafes_guncelle(self):
        if not self.secili_kafes_id:
            messagebox.showwarning("Uyari", "Guncellemek icin bir kafes secin.")
            return
        try:
            k = Kafes(self.k_no.get(), self.k_tur.get(), self.k_kapasite.get(), self.k_aciklama.get(), kafes_id=self.secili_kafes_id)
            self.vt.kafes_guncelle(k)
            self._kafes_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Kafes guncellendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _kafes_sil(self):
        if not self.secili_kafes_id:
            messagebox.showwarning("Uyari", "Silmek icin bir kafes secin.")
            return
        if messagebox.askyesno("Onay", "Secili kafesi silmek istiyor musunuz?"):
            self.vt.kafes_sil(self.secili_kafes_id)
            self._kafes_form_temizle()
            self.tum_verileri_yenile()

    def _kafes_secildi(self, _e):
        secim = self.kafes_tablo.selection()
        if not secim:
            return
        d = self.kafes_tablo.item(secim[0])["values"]
        self.secili_kafes_id = int(d[0])
        self.k_no.set(d[1])
        self.k_tur.set(d[2])
        self.k_kapasite.set(str(d[3]).split("/")[1].strip())
        self.k_aciklama.set(d[5])

    def _kafes_form_temizle(self):
        self.secili_kafes_id = None
        self.k_no.set("")
        self.k_tur.set("Kedi")
        self.k_kapasite.set("4")
        self.k_aciklama.set("")

    # ==================== 3. CALISANLAR SEKMESI ====================
    def _calisan_sekmesi_kur(self):
        sol = ctk.CTkFrame(self.sekme_calisan, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=12, width=340)
        sol.pack(side="left", fill="y", padx=(4, 8), pady=6)
        sol.pack_propagate(False)
        ctk.CTkLabel(sol, text="Calisan ve Mezuniyet", font=("Segoe UI", 14, "bold"), text_color=self.PEMBE_KOYU).pack(anchor="w", padx=12, pady=(10, 6))

        self.c_ad = tk.StringVar()
        self.c_gorev = tk.StringVar(value="Veteriner Hekim")
        self.c_mezuniyet = tk.StringVar()
        self.c_tel = tk.StringVar()
        self.c_tarih = tk.StringVar(value="2026-12-01")

        self._alan_ekle(sol, "Ad Soyad:", "entry", self.c_ad)
        self._alan_ekle(sol, "Gorev:", "menu", self.c_gorev, list(Calisan.GECERLI_GOREVLER))
        self._alan_ekle(sol, "Mezuniyet:", "entry", self.c_mezuniyet)
        self._alan_ekle(sol, "Telefon:", "entry", self.c_tel)
        self._alan_ekle(sol, "Ise Giris:", "entry", self.c_tarih)
        self._buton_grubu_ekle(sol, self._calisan_ekle, self._calisan_guncelle, self._calisan_sil, self._calisan_form_temizle)

        sag = ctk.CTkFrame(self.sekme_calisan, fg_color="transparent")
        sag.pack(side="right", fill="both", expand=True, padx=(4, 4), pady=6)
        self.calisan_tablo = self._tablo_olustur(
            sag,
            ("id", "ad", "gorev", "mezuniyet", "tel", "tarih"),
            [("id", "ID", 45, True), ("ad", "Ad Soyad", 140, False), ("gorev", "Gorev", 130, False), ("mezuniyet", "Mezuniyet", 250, False), ("tel", "Telefon", 105, False), ("tarih", "Ise Giris", 95, True)],
        )
        self.calisan_tablo.bind("<<TreeviewSelect>>", self._calisan_secildi)

    def _calisan_ekle(self):
        try:
            c = Calisan(self.c_ad.get(), self.c_gorev.get(), self.c_mezuniyet.get(), self.c_tel.get(), self.c_tarih.get())
            self.vt.calisan_ekle(c)
            self._calisan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", f"{c.ad_soyad} eklendi.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Hata", "Bu telefon numarasi baska bir calisana ait.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _calisan_guncelle(self):
        if not self.secili_calisan_id:
            messagebox.showwarning("Uyari", "Guncellemek icin bir calisan secin.")
            return
        try:
            c = Calisan(self.c_ad.get(), self.c_gorev.get(), self.c_mezuniyet.get(), self.c_tel.get(), self.c_tarih.get(), calisan_id=self.secili_calisan_id)
            self.vt.calisan_guncelle(c)
            self._calisan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Calisan guncellendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _calisan_sil(self):
        if not self.secili_calisan_id:
            messagebox.showwarning("Uyari", "Silmek icin bir calisan secin.")
            return
        if messagebox.askyesno("Onay", "Secili calisani silmek istiyor musunuz?"):
            self.vt.calisan_sil(self.secili_calisan_id)
            self._calisan_form_temizle()
            self.tum_verileri_yenile()

    def _calisan_secildi(self, _e):
        secim = self.calisan_tablo.selection()
        if not secim:
            return
        d = self.calisan_tablo.item(secim[0])["values"]
        self.secili_calisan_id = int(d[0])
        self.c_ad.set(d[1])
        self.c_gorev.set(d[2])
        self.c_mezuniyet.set(d[3])
        self.c_tel.set(str(d[4]))
        self.c_tarih.set(d[5])

    def _calisan_form_temizle(self):
        self.secili_calisan_id = None
        self.c_ad.set("")
        self.c_gorev.set("Veteriner Hekim")
        self.c_mezuniyet.set("")
        self.c_tel.set("")
        self.c_tarih.set("2026-12-01")

    # ==================== 4. BASVURANLAR SEKMESI ====================
    def _basvuran_sekmesi_kur(self):
        sol = ctk.CTkFrame(self.sekme_basvuran, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=12, width=340)
        sol.pack(side="left", fill="y", padx=(4, 8), pady=6)
        sol.pack_propagate(False)
        ctk.CTkLabel(sol, text="Basvuran Bilgileri", font=("Segoe UI", 14, "bold"), text_color=self.PEMBE_KOYU).pack(anchor="w", padx=12, pady=(10, 6))

        self.b_ad = tk.StringVar()
        self.b_tel = tk.StringVar()
        self.b_eposta = tk.StringVar()
        self.b_ev = tk.StringVar(value="Apartman")
        self.b_bahce = tk.BooleanVar(value=False)
        self.b_file = tk.BooleanVar(value=False)
        self.b_kafes = tk.BooleanVar(value=False)

        self._alan_ekle(sol, "Ad Soyad:", "entry", self.b_ad)
        self._alan_ekle(sol, "Telefon:", "entry", self.b_tel)
        self._alan_ekle(sol, "E-posta:", "entry", self.b_eposta)
        self._alan_ekle(sol, "Ev Tipi:", "menu", self.b_ev, ["Apartman", "Bahceli"])

        ctk.CTkCheckBox(sol, text="Bahce Var (Buyuk kopek icin)", variable=self.b_bahce, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=12, pady=4)
        ctk.CTkCheckBox(sol, text="Pencere Filesi Var (Kedi icin)", variable=self.b_file, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=12, pady=4)
        ctk.CTkCheckBox(sol, text="Ev Kafesi Hazir (Hamster/Kus)", variable=self.b_kafes, fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, text_color=self.YAZI_KOYU).pack(anchor="w", padx=12, pady=4)

        self._buton_grubu_ekle(sol, self._basvuran_ekle, self._basvuran_guncelle, self._basvuran_sil, self._basvuran_form_temizle)

        sag = ctk.CTkFrame(self.sekme_basvuran, fg_color="transparent")
        sag.pack(side="right", fill="both", expand=True, padx=(4, 4), pady=6)

        arama_bar = ctk.CTkFrame(sag, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=10)
        arama_bar.pack(fill="x", pady=(0, 8))
        self.b_arama = tk.StringVar()
        ctk.CTkLabel(arama_bar, text="Ara (Ad / Tel):", text_color=self.YAZI_KOYU).pack(side="left", padx=(12, 6), pady=8)
        arama_entry = ctk.CTkEntry(arama_bar, textvariable=self.b_arama, border_color=self.PEMBE_KENAR, fg_color="#FFFDFD", width=240)
        arama_entry.pack(side="left", padx=4)
        arama_entry.bind("<KeyRelease>", lambda _e: self._basvuranlari_tabloya_yukle())

        self.basvuran_tablo = self._tablo_olustur(
            sag,
            ("id", "ad", "tel", "eposta", "ev", "bahce", "file", "kafes"),
            [("id", "ID", 40, True), ("ad", "Ad Soyad", 140, False), ("tel", "Telefon", 100, False), ("eposta", "E-posta", 170, False), ("ev", "Ev Tipi", 80, False), ("bahce", "Bahce", 55, True), ("file", "File", 50, True), ("kafes", "Ev Kafesi", 70, True)],
        )
        self.basvuran_tablo.bind("<<TreeviewSelect>>", self._basvuran_secildi)

    def _basvuran_ekle(self):
        try:
            b = Basvuran(self.b_ad.get(), self.b_tel.get(), self.b_eposta.get(), self.b_ev.get(), self.b_bahce.get(), self.b_file.get(), self.b_kafes.get())
            self.vt.basvuran_ekle(b)
            self._basvuran_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", f"{b.ad_soyad} basvuran olarak eklendi.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Hata", "Bu telefon veya e-posta adresi zaten kayitli.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _basvuran_guncelle(self):
        if not self.secili_basvuran_id:
            messagebox.showwarning("Uyari", "Guncellemek icin bir basvuran secin.")
            return
        try:
            b = Basvuran(self.b_ad.get(), self.b_tel.get(), self.b_eposta.get(), self.b_ev.get(), self.b_bahce.get(), self.b_file.get(), self.b_kafes.get(), basvuran_id=self.secili_basvuran_id)
            self.vt.basvuran_guncelle(b)
            self._basvuran_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Basvuran guncellendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _basvuran_sil(self):
        if not self.secili_basvuran_id:
            messagebox.showwarning("Uyari", "Silmek icin bir basvuran secin.")
            return
        if messagebox.askyesno("Onay", "Secili basvurani silmek istiyor musunuz?"):
            try:
                self.vt.basvuran_sil(self.secili_basvuran_id)
                self._basvuran_form_temizle()
                self.tum_verileri_yenile()
                messagebox.showinfo("Basarili", "Basvuran silindi.")
            except sqlite3.IntegrityError:
                messagebox.showerror("Hata", "Bu kisinin sahiplendirme islemi oldugu icin silinemez.")

    def _basvuran_secildi(self, _e):
        secim = self.basvuran_tablo.selection()
        if not secim:
            return
        d = self.basvuran_tablo.item(secim[0])["values"]
        self.secili_basvuran_id = int(d[0])
        self.b_ad.set(d[1])
        self.b_tel.set(str(d[2]))
        self.b_eposta.set(d[3])
        self.b_ev.set(d[4])
        self.b_bahce.set(d[5] == "Evet")
        self.b_file.set(d[6] == "Evet")
        self.b_kafes.set(d[7] == "Evet")

    def _basvuran_form_temizle(self):
        self.secili_basvuran_id = None
        self.b_ad.set("")
        self.b_tel.set("")
        self.b_eposta.set("")
        self.b_ev.set("Apartman")
        self.b_bahce.set(False)
        self.b_file.set(False)
        self.b_kafes.set(False)

    # ==================== 5. SAHIPLENDIRME SEKMESI ====================
    def _sahiplendirme_sekmesi_kur(self):
        sol = ctk.CTkFrame(self.sekme_sahiplendirme, fg_color=self.PEMBE_KART, border_color=self.PEMBE_KENAR, border_width=1, corner_radius=12, width=340)
        sol.pack(side="left", fill="y", padx=(4, 8), pady=6)
        sol.pack_propagate(False)
        ctk.CTkLabel(sol, text="Sahiplendirme Islemi", font=("Segoe UI", 14, "bold"), text_color=self.PEMBE_KOYU).pack(anchor="w", padx=12, pady=(10, 6))

        self.s_hayvan = tk.StringVar(value="Yok")
        self.s_basvuran = tk.StringVar(value="Yok")
        self.s_calisan = tk.StringVar(value="Yok")
        self.s_not = tk.StringVar()

        self.s_hayvan_cb = self._alan_ekle(sol, "Hayvan:", "menu", self.s_hayvan, ["Yok"])
        self.s_basvuran_cb = self._alan_ekle(sol, "Basvuran:", "menu", self.s_basvuran, ["Yok"])
        self.s_calisan_cb = self._alan_ekle(sol, "Onaylayan:", "menu", self.s_calisan, ["Yok"])
        self._alan_ekle(sol, "Not / Red:", "entry", self.s_not)

        ctk.CTkButton(sol, text="Basvuru Olustur", fg_color=self.PEMBE_ANA, hover_color=self.PEMBE_KOYU, command=self._sahiplendirme_ekle).pack(fill="x", padx=12, pady=(14, 4))
        ctk.CTkButton(sol, text="Uygunlugu Kontrol Et ve Onayla", fg_color="#9E4F69", hover_color="#833E55", command=self._sahiplendirme_onayla).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(sol, text="Secili Basvuruyu Reddet", fg_color=self.PEMBE_ACIK, hover_color=self.PEMBE_KENAR, text_color=self.YAZI_KOYU, command=self._sahiplendirme_reddet).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(sol, text="Secili Kaydi Sil", fg_color=self.PEMBE_ACIK, hover_color=self.PEMBE_KENAR, text_color=self.YAZI_KOYU, command=self._sahiplendirme_sil).pack(fill="x", padx=12, pady=4)

        sag = ctk.CTkFrame(self.sekme_sahiplendirme, fg_color="transparent")
        sag.pack(side="right", fill="both", expand=True, padx=(4, 4), pady=6)
        self.sahiplendirme_tablo = self._tablo_olustur(
            sag,
            ("id", "hayvan", "tur", "basvuran", "calisan", "tarih", "durum", "not"),
            [("id", "ID", 40, True), ("hayvan", "Hayvan", 95, False), ("tur", "Tur", 70, False), ("basvuran", "Basvuran", 130, False), ("calisan", "Onaylayan", 125, False), ("tarih", "Tarih", 85, True), ("durum", "Durum", 85, True), ("not", "Notlar", 160, False)],
        )
        self.sahiplendirme_tablo.bind("<<TreeviewSelect>>", self._sahiplendirme_secildi)

    def _sahiplendirme_ekle(self):
        hayvan_id = self._sahiplendirme_hayvan_harita.get(self.s_hayvan.get())
        basvuran_id = self._sahiplendirme_basvuran_harita.get(self.s_basvuran.get())
        calisan_id = self._calisan_harita.get(self.s_calisan.get())
        if not hayvan_id or not basvuran_id:
            messagebox.showwarning("Uyari", "Lutfen bir hayvan ve bir basvuran secin.")
            return
        try:
            islem = Sahiplendirme(hayvan_id, basvuran_id, calisan_id=calisan_id, notlar=self.s_not.get())
            self.vt.sahiplendirme_ekle(islem)
            self.s_not.set("")
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Sahiplendirme basvurusu olusturuldu.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _sahiplendirme_onayla(self):
        if not self.secili_islem_id:
            messagebox.showwarning("Uyari", "Onaylamak icin tablodan bir basvuru secin.")
            return
        try:
            mesaj = self.vt.sahiplendirme_onayla(self.secili_islem_id, calisan_id=self._calisan_harita.get(self.s_calisan.get()))
            self.secili_islem_id = None
            self.tum_verileri_yenile()
            messagebox.showinfo("Onaylandi", mesaj)
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Uygunluk / Onay Hatasi", str(hata))

    def _sahiplendirme_reddet(self):
        if not self.secili_islem_id:
            messagebox.showwarning("Uyari", "Reddetmek icin tablodan bir basvuru secin.")
            return
        try:
            mesaj = self.vt.sahiplendirme_reddet(self.secili_islem_id, self.s_not.get())
            self.secili_islem_id = None
            self.s_not.set("")
            self.tum_verileri_yenile()
            messagebox.showinfo("Reddedildi", mesaj)
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _sahiplendirme_sil(self):
        if not self.secili_islem_id:
            messagebox.showwarning("Uyari", "Silmek icin tablodan bir kayit secin.")
            return
        if messagebox.askyesno("Onay", "Secili sahiplendirme kaydini silmek istiyor musunuz?"):
            self.vt.sahiplendirme_sil(self.secili_islem_id)
            self.secili_islem_id = None
            self.tum_verileri_yenile()

    def _sahiplendirme_secildi(self, _e):
        secim = self.sahiplendirme_tablo.selection()
        if secim:
            self.secili_islem_id = int(self.sahiplendirme_tablo.item(secim[0])["values"][0])

    # ==================== VERILERI YENILEME ====================
    def tum_verileri_yenile(self):
        ozet = self.vt.ozet_istatistikler()
        for k, lbl in self.ozet_etiketleri.items():
            lbl.configure(text=str(ozet[k]))

        self._kafesleri_tabloya_yukle()
        self._calisanlari_tabloya_yukle()
        self._hayvanlari_tabloya_yukle()
        self._basvuranlari_tabloya_yukle()
        self._sahiplendirmeleri_tabloya_yukle()

    def _kafesleri_tabloya_yukle(self):
        self.kafes_tablo.delete(*self.kafes_tablo.get_children())
        self._kafes_harita = {"Yok": None}
        for k in self.vt.kafesleri_listele():
            bos = max(0, k["kapasite"] - k["mevcut_hayvan"])
            self.kafes_tablo.insert("", "end", values=(k["kafes_id"], k["kafes_no"], k["uygun_tur"], f"{k['mevcut_hayvan']} / {k['kapasite']}", bos, k["aciklama"] or ""))
            self._kafes_harita[f"{k['kafes_no']} ({k['uygun_tur']} - {k['mevcut_hayvan']}/{k['kapasite']})"] = k["kafes_id"]
        self.h_kafes_cb.configure(values=list(self._kafes_harita.keys()))
        if self.h_kafes.get() not in self._kafes_harita:
            self.h_kafes.set("Yok")

    def _calisanlari_tabloya_yukle(self):
        self.calisan_tablo.delete(*self.calisan_tablo.get_children())
        self._calisan_harita = {"Yok": None}
        for c in self.vt.calisanlari_listele():
            self.calisan_tablo.insert("", "end", values=(c["calisan_id"], c["ad_soyad"], c["gorev"], c["mezuniyet"], c["telefon"], c["ise_giris_tarihi"]))
            self._calisan_harita[f"{c['ad_soyad']} ({c['gorev']})"] = c["calisan_id"]
        secenekler = list(self._calisan_harita.keys())
        self.h_calisan_cb.configure(values=secenekler)
        self.s_calisan_cb.configure(values=secenekler)
        if self.h_calisan.get() not in self._calisan_harita:
            self.h_calisan.set("Yok")
        if self.s_calisan.get() not in self._calisan_harita:
            self.s_calisan.set("Yok")

    def _hayvanlari_tabloya_yukle(self):
        self.hayvan_tablo.delete(*self.hayvan_tablo.get_children())
        for h in self.vt.hayvanlari_listele(self.f_tur.get(), self.f_durum.get()):
            self.hayvan_tablo.insert("", "end", values=(h["hayvan_id"], h["ad"], h["tur"], h["yas"], h["cinsiyet"], "Tamam" if h["asi_tamam"] else "Eksik", h["durum"], h["kafes_no"] or "-", h["calisan_adi"] or "-"))

        self._sahiplendirme_hayvan_harita = {}
        for h in self.vt.hayvanlari_listele("Tumu", "Barinakta"):
            self._sahiplendirme_hayvan_harita[f"#{h['hayvan_id']} - {h['ad']} ({h['tur']})"] = h["hayvan_id"]
        secenekler = list(self._sahiplendirme_hayvan_harita.keys()) or ["Yok"]
        self.s_hayvan_cb.configure(values=secenekler)
        if self.s_hayvan.get() not in self._sahiplendirme_hayvan_harita:
            self.s_hayvan.set(secenekler[0])

    def _basvuranlari_tabloya_yukle(self):
        self.basvuran_tablo.delete(*self.basvuran_tablo.get_children())
        self._sahiplendirme_basvuran_harita = {}
        for b in self.vt.basvuranlari_listele(self.b_arama.get()):
            self.basvuran_tablo.insert("", "end", values=(b["basvuran_id"], b["ad_soyad"], b["telefon"], b["eposta"], b["ev_tipi"], "Evet" if b["bahce_var"] else "Hayir", "Evet" if b["pencere_filesi"] else "Hayir", "Evet" if b["kafes_hazir"] else "Hayir"))
            self._sahiplendirme_basvuran_harita[f"#{b['basvuran_id']} - {b['ad_soyad']} ({b['ev_tipi']})"] = b["basvuran_id"]
        secenekler = list(self._sahiplendirme_basvuran_harita.keys()) or ["Yok"]
        self.s_basvuran_cb.configure(values=secenekler)
        if self.s_basvuran.get() not in self._sahiplendirme_basvuran_harita:
            self.s_basvuran.set(secenekler[0])

    def _sahiplendirmeleri_tabloya_yukle(self):
        self.sahiplendirme_tablo.delete(*self.sahiplendirme_tablo.get_children())
        for s in self.vt.sahiplendirmeleri_listele():
            self.sahiplendirme_tablo.insert("", "end", values=(s["islem_id"], s["hayvan_adi"], s["tur"], s["basvuran_adi"], s["calisan_adi"] or "-", s["basvuru_tarihi"], s["onay_durumu"], s["notlar"] or ""))