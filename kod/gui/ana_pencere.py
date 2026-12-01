import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from models.basvuran import Basvuran
from models.calisan import Calisan
from models.hayvan import Hamster, Kedi, Kopek, Kus
from models.kafes import Kafes
from models.sahiplendirme import Sahiplendirme


class AnaPencere(tk.Tk):
    """Hayvan Barinagi Sahiplendirme Sistemi 5 sekmeli masaustu arayuzu."""

    def __init__(self, veritabani):
        super().__init__()
        self.vt = veritabani
        self.title("Hayvan Barinagi Sahiplendirme ve Yonetim Sistemi")
        self.geometry("1220x740")
        self.minsize(1080, 660)
        self.configure(bg="#FAF1F4")

        self.secili_hayvan_id = None
        self.secili_kafes_id = None
        self.secili_calisan_id = None
        self.secili_basvuran_id = None
        self.secili_islem_id = None

        self._kafes_harita = {}
        self._calisan_harita = {}
        self._sahiplendirme_hayvan_harita = {}
        self._sahiplendirme_basvuran_harita = {}

        self._stil_ayarla()
        self._ust_panel_olustur()
        self._sekmeleri_olustur()
        self.tum_verileri_yenile()

    def _stil_ayarla(self):
        stil = ttk.Style(self)
        stil.theme_use("clam")
        stil.configure("TNotebook", background="#FAF1F4", borderwidth=0)
        stil.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(14, 8), background="#EEDAE1",
                       foreground="#5C2D3D")
        stil.map("TNotebook.Tab", background=[("selected", "#FFFFFF")], foreground=[("selected", "#9E4F69")])
        stil.configure("Treeview", rowheight=26, font=("Segoe UI", 9), background="#FFFFFF", fieldbackground="#FFFFFF")
        stil.map("Treeview", background=[("selected", "#E8C6D1")], foreground=[("selected", "#3B1D26")])
        stil.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#B86B82", foreground="white")
        stil.map("Treeview.Heading", background=[("active", "#A3586F")])
        stil.configure("TLabelframe", background="#FFFFFF")
        stil.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground="#9E4F69", background="#FFFFFF")
        stil.configure("TFrame", background="#FAF1F4")
        stil.configure("Card.TFrame", background="#FFFFFF")
        stil.configure("TLabel", background="#FFFFFF", font=("Segoe UI", 9), foreground="#3B1D26")
        stil.configure("TCheckbutton", background="#FFFFFF", font=("Segoe UI", 9), foreground="#3B1D26")
        stil.configure("TButton", font=("Segoe UI", 9), padding=(8, 5), background="#F2DFE6", foreground="#4A2230")
        stil.map("TButton", background=[("active", "#E5C5D0")])
        stil.configure("Primary.TButton", font=("Segoe UI", 9, "bold"), padding=(10, 6), background="#C97C93",
                       foreground="white")
        stil.map("Primary.TButton", background=[("active", "#B86B82")])

    def _ust_panel_olustur(self):
        ust = tk.Frame(self, bg="#B86B82", pady=13, padx=16)
        ust.pack(fill="x")

        tk.Label(
            ust,
            text="Hayvan Barinagi Sahiplendirme ve Yonetim Sistemi",
            font=("Segoe UI", 15, "bold"),
            fg="white",
            bg="#B86B82",
        ).pack(side="left")

        ozet_cerceve = tk.Frame(self, bg="#FAF1F4", pady=8, padx=16)
        ozet_cerceve.pack(fill="x")

        self.ozet_etiketleri = {}
        kartlar = [
            ("barinakta", "Barinaktaki Hayvan", "#B86B82"),
            ("sahiplendirilen", "Sahiplendirilen", "#8F4A62"),
            ("kafes_sayisi", "Toplam Kafes", "#C46D85"),
            ("calisan_sayisi", "Calisan Sayisi", "#7D4E6D"),
            ("bekleyen", "Bekleyen Basvuru", "#C97A63"),
        ]
        for anahtar, baslik, renk in kartlar:
            kart = tk.Frame(ozet_cerceve, bg="#FFF9FB", highlightbackground="#E5C5D0", highlightthickness=1, padx=14,
                            pady=8)
            kart.pack(side="left", expand=True, fill="x", padx=5)
            tk.Label(kart, text=baslik, font=("Segoe UI", 9), fg="#6B4854", bg="#FFF9FB").pack(anchor="w")
            deger_lbl = tk.Label(kart, text="0", font=("Segoe UI", 16, "bold"), fg=renk, bg="#FFF9FB")
            deger_lbl.pack(anchor="w")
            self.ozet_etiketleri[anahtar] = deger_lbl

    def _sekmeleri_olustur(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        self.sekme_hayvan = ttk.Frame(self.notebook)
        self.sekme_kafes = ttk.Frame(self.notebook)
        self.sekme_calisan = ttk.Frame(self.notebook)
        self.sekme_basvuran = ttk.Frame(self.notebook)
        self.sekme_sahiplendirme = ttk.Frame(self.notebook)

        self.notebook.add(self.sekme_hayvan, text="1. Hayvanlar")
        self.notebook.add(self.sekme_kafes, text="2. Kafesler")
        self.notebook.add(self.sekme_calisan, text="3. Calisanlar")
        self.notebook.add(self.sekme_basvuran, text="4. Basvuranlar")
        self.notebook.add(self.sekme_sahiplendirme, text="5. Sahiplendirme")

        self._hayvan_sekmesi_kur()
        self._kafes_sekmesi_kur()
        self._calisan_sekmesi_kur()
        self._basvuran_sekmesi_kur()
        self._sahiplendirme_sekmesi_kur()

    # ==================== 1. HAYVANLAR SEKMESI ====================
    def _hayvan_sekmesi_kur(self):
        sol = ttk.LabelFrame(self.sekme_hayvan, text="Hayvan Bilgileri", padding=12)
        sol.pack(side="left", fill="y", padx=(8, 6), pady=8)

        self.h_ad = tk.StringVar()
        self.h_tur = tk.StringVar(value="Kedi")
        self.h_yas = tk.StringVar(value="1")
        self.h_cinsiyet = tk.StringVar(value="Disi")
        self.h_durum = tk.StringVar(value="Barinakta")
        self.h_kafes = tk.StringVar()
        self.h_calisan = tk.StringVar()
        self.h_asi = tk.BooleanVar(value=True)
        self.h_kisir = tk.BooleanVar(value=False)
        self.h_ev_ici = tk.BooleanVar(value=True)
        self.h_boyut = tk.StringVar(value="Orta")
        self.h_egitim = tk.StringVar(value="Yok")
        self.h_gece = tk.BooleanVar(value=True)
        self.h_konusma = tk.BooleanVar(value=False)

        alanlar = [
            ("Ad:", ttk.Entry(sol, textvariable=self.h_ad, width=26)),
            ("Tur:", ttk.Combobox(sol, textvariable=self.h_tur, values=("Kedi", "Kopek", "Hamster", "Kus"), state="readonly", width=24)),
            ("Yas:", ttk.Entry(sol, textvariable=self.h_yas, width=26)),
            ("Cinsiyet:", ttk.Combobox(sol, textvariable=self.h_cinsiyet, values=("Disi", "Erkek"), state="readonly", width=24)),
            ("Durum:", ttk.Combobox(sol, textvariable=self.h_durum, values=("Barinakta", "Rezerve", "Sahiplendirildi"), state="readonly", width=24)),
        ]
        for i, (etiket, widget) in enumerate(alanlar):
            ttk.Label(sol, text=etiket).grid(row=i, column=0, sticky="w", pady=3)
            widget.grid(row=i, column=1, sticky="ew", pady=3, padx=(6, 0))
            if etiket == "Tur:":
                widget.bind("<<ComboboxSelected>>", lambda _e: self._tur_ozel_alanlari_guncelle())

        ttk.Label(sol, text="Kafes:").grid(row=5, column=0, sticky="w", pady=3)
        self.h_kafes_cb = ttk.Combobox(sol, textvariable=self.h_kafes, state="readonly", width=24)
        self.h_kafes_cb.grid(row=5, column=1, sticky="ew", pady=3, padx=(6, 0))

        ttk.Label(sol, text="Sorumlu:").grid(row=6, column=0, sticky="w", pady=3)
        self.h_calisan_cb = ttk.Combobox(sol, textvariable=self.h_calisan, state="readonly", width=24)
        self.h_calisan_cb.grid(row=6, column=1, sticky="ew", pady=3, padx=(6, 0))

        ttk.Checkbutton(sol, text="Zorunlu Asilar Tamam", variable=self.h_asi).grid(row=7, column=0, columnspan=2, sticky="w", pady=4)

        self.tur_ozel_frame = ttk.LabelFrame(sol, text="Ture Ozel Ozellikler", padding=8)
        self.tur_ozel_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=6)
        self._tur_ozel_alanlari_guncelle()

        btn_frame = ttk.Frame(sol, style="Card.TFrame")
        btn_frame.grid(row=9, column=0, columnspan=2, pady=(10, 0), sticky="ew")
        ttk.Button(btn_frame, text="Ekle", style="Primary.TButton", command=self._hayvan_ekle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn_frame, text="Guncelle", command=self._hayvan_guncelle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn_frame, text="Sil", command=self._hayvan_sil).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn_frame, text="Temizle", command=self._hayvan_form_temizle).pack(side="left", expand=True, fill="x", padx=2)

        sag = ttk.Frame(self.sekme_hayvan)
        sag.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)

        filtre = tk.Frame(sag, bg="white", padx=8, pady=6)
        filtre.pack(fill="x", pady=(0, 6))
        self.f_tur = tk.StringVar(value="Tumu")
        self.f_durum = tk.StringVar(value="Tumu")
        ttk.Label(filtre, text="Tur Filtresi:").pack(side="left")
        f_tur_cb = ttk.Combobox(filtre, textvariable=self.f_tur, values=("Tumu", "Kedi", "Kopek", "Hamster", "Kus"), state="readonly", width=12)
        f_tur_cb.pack(side="left", padx=(4, 12))
        f_tur_cb.bind("<<ComboboxSelected>>", lambda _e: self._hayvanlari_tabloya_yukle())

        ttk.Label(filtre, text="Durum:").pack(side="left")
        f_durum_cb = ttk.Combobox(filtre, textvariable=self.f_durum, values=("Tumu", "Barinakta", "Rezerve", "Sahiplendirildi"), state="readonly", width=15)
        f_durum_cb.pack(side="left", padx=4)
        f_durum_cb.bind("<<ComboboxSelected>>", lambda _e: self._hayvanlari_tabloya_yukle())

        sutunlar = ("id", "ad", "tur", "yas", "cinsiyet", "asi", "durum", "kafes", "calisan")
        self.hayvan_tablo = ttk.Treeview(sag, columns=sutunlar, show="headings")
        basliklar = [("id", "ID", 45), ("ad", "Ad", 100), ("tur", "Tur", 75), ("yas", "Yas", 45), ("cinsiyet", "Cinsiyet", 70), ("asi", "Asi", 65), ("durum", "Durum", 105), ("kafes", "Kafes", 75), ("calisan", "Sorumlu Calisan", 145)]
        for s, b, g in basliklar:
            self.hayvan_tablo.heading(s, text=b)
            self.hayvan_tablo.column(s, width=g, anchor="center" if s in ("id", "yas", "asi") else "w")
        self.hayvan_tablo.pack(fill="both", expand=True)
        self.hayvan_tablo.bind("<<TreeviewSelect>>", self._hayvan_secildi)

    def _tur_ozel_alanlari_guncelle(self):
        for w in self.tur_ozel_frame.winfo_children():
            w.destroy()
        tur = self.h_tur.get()
        if tur == "Kedi":
            ttk.Checkbutton(self.tur_ozel_frame, text="Kisirlastirildi", variable=self.h_kisir).pack(anchor="w")
            ttk.Checkbutton(self.tur_ozel_frame, text="Ev Ici Uyumlu", variable=self.h_ev_ici).pack(anchor="w")
        elif tur == "Kopek":
            ttk.Label(self.tur_ozel_frame, text="Boyut:").pack(anchor="w")
            ttk.Combobox(self.tur_ozel_frame, textvariable=self.h_boyut, values=("Kucuk", "Orta", "Buyuk"), state="readonly", width=22).pack(fill="x", pady=2)
            ttk.Label(self.tur_ozel_frame, text="Egitim Durumu:").pack(anchor="w")
            ttk.Entry(self.tur_ozel_frame, textvariable=self.h_egitim, width=24).pack(fill="x", pady=2)
        elif tur == "Hamster":
            ttk.Checkbutton(self.tur_ozel_frame, text="Gece Aktif", variable=self.h_gece).pack(anchor="w")
        elif tur == "Kus":
            ttk.Checkbutton(self.tur_ozel_frame, text="Konusma Yetenegi Var", variable=self.h_konusma).pack(anchor="w")

    def _formdan_hayvan_nesnesi(self, hayvan_id=None):
        tur = self.h_tur.get()
        kafes_id = self._kafes_harita.get(self.h_kafes.get())
        calisan_id = self._calisan_harita.get(self.h_calisan.get())
        ortak = dict(
            ad=self.h_ad.get(),
            yas=self.h_yas.get(),
            cinsiyet=self.h_cinsiyet.get(),
            asi_tamam=self.h_asi.get(),
            durum=self.h_durum.get(),
            kafes_id=kafes_id,
            sorumlu_calisan_id=calisan_id,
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
            hayvan = self._formdan_hayvan_nesnesi()
            self.vt.hayvan_ekle(hayvan)
            self._hayvan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", f"{hayvan.ad} barinak envanterine eklendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _hayvan_guncelle(self):
        if not self.secili_hayvan_id:
            messagebox.showwarning("Uyari", "Guncellemek icin tablodan bir hayvan secin.")
            return
        try:
            hayvan = self._formdan_hayvan_nesnesi(hayvan_id=self.secili_hayvan_id)
            self.vt.hayvan_guncelle(hayvan)
            self._hayvan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Hayvan kaydi guncellendi.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _hayvan_sil(self):
        if not self.secili_hayvan_id:
            messagebox.showwarning("Uyari", "Silmek icin tablodan bir hayvan secin.")
            return
        if not messagebox.askyesno("Onay", "Secili hayvan kaydini silmek istiyor musunuz?"):
            return
        try:
            self.vt.hayvan_sil(self.secili_hayvan_id)
            self._hayvan_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", "Hayvan kaydi silindi.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Hata", "Bu hayvanin sahiplendirme kaydi oldugu icin silinemez.")
        except sqlite3.Error as hata:
            messagebox.showerror("Hata", str(hata))

    def _hayvan_secildi(self, _event):
        secim = self.hayvan_tablo.selection()
        if not secim:
            return
        hayvan_id = int(self.hayvan_tablo.item(secim[0])["values"][0])
        h = self.vt.hayvan_getir(hayvan_id)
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
        sol = ttk.LabelFrame(self.sekme_kafes, text="Kafes Bilgileri", padding=12)
        sol.pack(side="left", fill="y", padx=(8, 6), pady=8)

        self.k_no = tk.StringVar()
        self.k_tur = tk.StringVar(value="Kedi")
        self.k_kapasite = tk.StringVar(value="4")
        self.k_aciklama = tk.StringVar()

        for i, (et, w) in enumerate([
            ("Kafes No:", ttk.Entry(sol, textvariable=self.k_no, width=25)),
            ("Uygun Tur:", ttk.Combobox(sol, textvariable=self.k_tur, values=("Kedi", "Kopek", "Hamster", "Kus"), state="readonly", width=23)),
            ("Kapasite:", ttk.Entry(sol, textvariable=self.k_kapasite, width=25)),
            ("Aciklama:", ttk.Entry(sol, textvariable=self.k_aciklama, width=25)),
        ]):
            ttk.Label(sol, text=et).grid(row=i, column=0, sticky="w", pady=4)
            w.grid(row=i, column=1, sticky="ew", pady=4, padx=(6, 0))

        btn = ttk.Frame(sol, style="Card.TFrame")
        btn.grid(row=4, column=0, columnspan=2, pady=(12, 0), sticky="ew")
        ttk.Button(btn, text="Ekle", style="Primary.TButton", command=self._kafes_ekle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Guncelle", command=self._kafes_guncelle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Sil", command=self._kafes_sil).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Temizle", command=self._kafes_form_temizle).pack(side="left", expand=True, fill="x", padx=2)

        sag = ttk.Frame(self.sekme_kafes)
        sag.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)
        self.kafes_tablo = ttk.Treeview(sag, columns=("id", "no", "tur", "doluluk", "bos", "aciklama"), show="headings")
        for s, b, g in [("id", "ID", 45), ("no", "Kafes No", 95), ("tur", "Uygun Tur", 95), ("doluluk", "Mevcut / Kapasite", 130), ("bos", "Bos Yer", 80), ("aciklama", "Aciklama", 280)]:
            self.kafes_tablo.heading(s, text=b)
            self.kafes_tablo.column(s, width=g, anchor="center" if s in ("id", "doluluk", "bos") else "w")
        self.kafes_tablo.pack(fill="both", expand=True)
        self.kafes_tablo.bind("<<TreeviewSelect>>", self._kafes_secildi)

    def _kafes_ekle(self):
        try:
            kafes = Kafes(self.k_no.get(), self.k_tur.get(), self.k_kapasite.get(), self.k_aciklama.get())
            self.vt.kafes_ekle(kafes)
            self._kafes_form_temizle()
            self.tum_verileri_yenile()
            messagebox.showinfo("Basarili", f"{kafes.kafes_no} kafesi eklendi.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Hata", "Bu kafes numarasi zaten kayitli.")
        except (ValueError, sqlite3.Error) as hata:
            messagebox.showerror("Hata", str(hata))

    def _kafes_guncelle(self):
        if not self.secili_kafes_id:
            messagebox.showwarning("Uyari", "Guncellemek icin bir kafes secin.")
            return
        try:
            kafes = Kafes(self.k_no.get(), self.k_tur.get(), self.k_kapasite.get(), self.k_aciklama.get(), kafes_id=self.secili_kafes_id)
            self.vt.kafes_guncelle(kafes)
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
            try:
                self.vt.kafes_sil(self.secili_kafes_id)
                self._kafes_form_temizle()
                self.tum_verileri_yenile()
                messagebox.showinfo("Basarili", "Kafes silindi.")
            except sqlite3.Error as hata:
                messagebox.showerror("Hata", str(hata))

    def _kafes_secildi(self, _event):
        secim = self.kafes_tablo.selection()
        if not secim:
            return
        degerler = self.kafes_tablo.item(secim[0])["values"]
        self.secili_kafes_id = int(degerler[0])
        self.k_no.set(degerler[1])
        self.k_tur.set(degerler[2])
        self.k_kapasite.set(str(degerler[3]).split("/")[1].strip())
        self.k_aciklama.set(degerler[5])

    def _kafes_form_temizle(self):
        self.secili_kafes_id = None
        self.k_no.set("")
        self.k_tur.set("Kedi")
        self.k_kapasite.set("4")
        self.k_aciklama.set("")

    # ==================== 3. CALISANLAR SEKMESI ====================
    def _calisan_sekmesi_kur(self):
        sol = ttk.LabelFrame(self.sekme_calisan, text="Calisan ve Mezuniyet Bilgileri", padding=12)
        sol.pack(side="left", fill="y", padx=(8, 6), pady=8)

        self.c_ad = tk.StringVar()
        self.c_gorev = tk.StringVar(value="Veteriner Hekim")
        self.c_mezuniyet = tk.StringVar()
        self.c_tel = tk.StringVar()
        self.c_tarih = tk.StringVar(value="2026-11-30")

        for i, (et, w) in enumerate([
            ("Ad Soyad:", ttk.Entry(sol, textvariable=self.c_ad, width=26)),
            ("Gorev:", ttk.Combobox(sol, textvariable=self.c_gorev, values=Calisan.GECERLI_GOREVLER, state="readonly", width=24)),
            ("Mezuniyet:", ttk.Entry(sol, textvariable=self.c_mezuniyet, width=26)),
            ("Telefon:", ttk.Entry(sol, textvariable=self.c_tel, width=26)),
            ("Ise Giris:", ttk.Entry(sol, textvariable=self.c_tarih, width=26)),
        ]):
            ttk.Label(sol, text=et).grid(row=i, column=0, sticky="w", pady=4)
            w.grid(row=i, column=1, sticky="ew", pady=4, padx=(6, 0))

        btn = ttk.Frame(sol, style="Card.TFrame")
        btn.grid(row=5, column=0, columnspan=2, pady=(12, 0), sticky="ew")
        ttk.Button(btn, text="Ekle", style="Primary.TButton", command=self._calisan_ekle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Guncelle", command=self._calisan_guncelle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Sil", command=self._calisan_sil).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Temizle", command=self._calisan_form_temizle).pack(side="left", expand=True, fill="x", padx=2)

        sag = ttk.Frame(self.sekme_calisan)
        sag.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)
        self.calisan_tablo = ttk.Treeview(sag, columns=("id", "ad", "gorev", "mezuniyet", "tel", "tarih"), show="headings")
        for s, b, g in [("id", "ID", 45), ("ad", "Ad Soyad", 140), ("gorev", "Gorev", 130), ("mezuniyet", "Mezuniyet", 250), ("tel", "Telefon", 105), ("tarih", "Ise Giris", 95)]:
            self.calisan_tablo.heading(s, text=b)
            self.calisan_tablo.column(s, width=g, anchor="center" if s in ("id", "tarih") else "w")
        self.calisan_tablo.pack(fill="both", expand=True)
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
            try:
                self.vt.calisan_sil(self.secili_calisan_id)
                self._calisan_form_temizle()
                self.tum_verileri_yenile()
                messagebox.showinfo("Basarili", "Calisan silindi.")
            except sqlite3.Error as hata:
                messagebox.showerror("Hata", str(hata))

    def _calisan_secildi(self, _event):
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
        self.c_tarih.set("2026-11-30")

    # ==================== 4. BASVURANLAR SEKMESI ====================
    def _basvuran_sekmesi_kur(self):
        sol = ttk.LabelFrame(self.sekme_basvuran, text="Basvuran Bilgileri", padding=12)
        sol.pack(side="left", fill="y", padx=(8, 6), pady=8)

        self.b_ad = tk.StringVar()
        self.b_tel = tk.StringVar()
        self.b_eposta = tk.StringVar()
        self.b_ev = tk.StringVar(value="Apartman")
        self.b_bahce = tk.BooleanVar(value=False)
        self.b_file = tk.BooleanVar(value=False)
        self.b_kafes = tk.BooleanVar(value=False)

        for i, (et, w) in enumerate([
            ("Ad Soyad:", ttk.Entry(sol, textvariable=self.b_ad, width=26)),
            ("Telefon:", ttk.Entry(sol, textvariable=self.b_tel, width=26)),
            ("E-posta:", ttk.Entry(sol, textvariable=self.b_eposta, width=26)),
            ("Ev Tipi:", ttk.Combobox(sol, textvariable=self.b_ev, values=("Apartman", "Bahceli"), state="readonly", width=24)),
        ]):
            ttk.Label(sol, text=et).grid(row=i, column=0, sticky="w", pady=4)
            w.grid(row=i, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Checkbutton(sol, text="Bahce Var (Buyuk kopek icin)", variable=self.b_bahce).grid(row=4, column=0, columnspan=2, sticky="w", pady=3)
        ttk.Checkbutton(sol, text="Pencere Filesi Var (Kedi icin)", variable=self.b_file).grid(row=5, column=0, columnspan=2, sticky="w", pady=3)
        ttk.Checkbutton(sol, text="Ev Kafesi Hazir (Hamster/Kus icin)", variable=self.b_kafes).grid(row=6, column=0, columnspan=2, sticky="w", pady=3)

        btn = ttk.Frame(sol, style="Card.TFrame")
        btn.grid(row=7, column=0, columnspan=2, pady=(12, 0), sticky="ew")
        ttk.Button(btn, text="Ekle", style="Primary.TButton", command=self._basvuran_ekle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Guncelle", command=self._basvuran_guncelle).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Sil", command=self._basvuran_sil).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btn, text="Temizle", command=self._basvuran_form_temizle).pack(side="left", expand=True, fill="x", padx=2)

        sag = ttk.Frame(self.sekme_basvuran)
        sag.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)

        arama_bar = tk.Frame(sag, bg="white", padx=8, pady=6)
        arama_bar.pack(fill="x", pady=(0, 6))
        self.b_arama = tk.StringVar()
        ttk.Label(arama_bar, text="Ara (Ad / Tel):").pack(side="left")
        arama_entry = ttk.Entry(arama_bar, textvariable=self.b_arama, width=28)
        arama_entry.pack(side="left", padx=6)
        arama_entry.bind("<KeyRelease>", lambda _e: self._basvuranlari_tabloya_yukle())

        self.basvuran_tablo = ttk.Treeview(sag, columns=("id", "ad", "tel", "eposta", "ev", "bahce", "file", "kafes"), show="headings")
        for s, b, g in [("id", "ID", 40), ("ad", "Ad Soyad", 140), ("tel", "Telefon", 100), ("eposta", "E-posta", 170), ("ev", "Ev Tipi", 80), ("bahce", "Bahce", 55), ("file", "File", 50), ("kafes", "Ev Kafesi", 70)]:
            self.basvuran_tablo.heading(s, text=b)
            self.basvuran_tablo.column(s, width=g, anchor="center" if s in ("id", "bahce", "file", "kafes") else "w")
        self.basvuran_tablo.pack(fill="both", expand=True)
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

    def _basvuran_secildi(self, _event):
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
        sol = ttk.LabelFrame(self.sekme_sahiplendirme, text="Sahiplendirme Islemi", padding=12)
        sol.pack(side="left", fill="y", padx=(8, 6), pady=8)

        self.s_hayvan = tk.StringVar()
        self.s_basvuran = tk.StringVar()
        self.s_calisan = tk.StringVar()
        self.s_not = tk.StringVar()

        ttk.Label(sol, text="Hayvan (Barinakta):").grid(row=0, column=0, sticky="w", pady=4)
        self.s_hayvan_cb = ttk.Combobox(sol, textvariable=self.s_hayvan, state="readonly", width=26)
        self.s_hayvan_cb.grid(row=0, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(sol, text="Basvuran:").grid(row=1, column=0, sticky="w", pady=4)
        self.s_basvuran_cb = ttk.Combobox(sol, textvariable=self.s_basvuran, state="readonly", width=26)
        self.s_basvuran_cb.grid(row=1, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(sol, text="Onaylayan Calisan:").grid(row=2, column=0, sticky="w", pady=4)
        self.s_calisan_cb = ttk.Combobox(sol, textvariable=self.s_calisan, state="readonly", width=26)
        self.s_calisan_cb.grid(row=2, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(sol, text="Not / Red Nedeni:").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(sol, textvariable=self.s_not, width=28).grid(row=3, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Button(sol, text="Basvuru Olustur", style="Primary.TButton", command=self._sahiplendirme_ekle).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 4))
        ttk.Button(sol, text="Uygunlugu Kontrol Et ve Onayla", command=self._sahiplendirme_onayla).grid(row=5, column=0, columnspan=2, sticky="ew", pady=4)
        ttk.Button(sol, text="Secili Basvuruyu Reddet", command=self._sahiplendirme_reddet).grid(row=6, column=0, columnspan=2, sticky="ew", pady=4)
        ttk.Button(sol, text="Secili Kaydi Sil", command=self._sahiplendirme_sil).grid(row=7, column=0, columnspan=2, sticky="ew", pady=4)

        sag = ttk.Frame(self.sekme_sahiplendirme)
        sag.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)
        self.sahiplendirme_tablo = ttk.Treeview(sag, columns=("id", "hayvan", "tur", "basvuran", "calisan", "tarih", "durum", "not"), show="headings")
        for s, b, g in [("id", "ID", 40), ("hayvan", "Hayvan", 95), ("tur", "Tur", 70), ("basvuran", "Basvuran", 130), ("calisan", "Onaylayan", 125), ("tarih", "Tarih", 85), ("durum", "Durum", 85), ("not", "Notlar", 160)]:
            self.sahiplendirme_tablo.heading(s, text=b)
            self.sahiplendirme_tablo.column(s, width=g, anchor="center" if s in ("id", "tarih", "durum") else "w")
        self.sahiplendirme_tablo.pack(fill="both", expand=True)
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
        calisan_id = self._calisan_harita.get(self.s_calisan.get())
        try:
            mesaj = self.vt.sahiplendirme_onayla(self.secili_islem_id, calisan_id=calisan_id)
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

    def _sahiplendirme_secildi(self, _event):
        secim = self.sahiplendirme_tablo.selection()
        if secim:
            self.secili_islem_id = int(self.sahiplendirme_tablo.item(secim[0])["values"][0])

    # ==================== VERILERI YENILEME ====================
    def tum_verileri_yenile(self):
        ozet = self.vt.ozet_istatistikler()
        for k, lbl in self.ozet_etiketleri.items():
            lbl.config(text=str(ozet[k]))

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
            etiket = f"{k['kafes_no']} ({k['uygun_tur']} - {k['mevcut_hayvan']}/{k['kapasite']})"
            self._kafes_harita[etiket] = k["kafes_id"]
        self.h_kafes_cb["values"] = list(self._kafes_harita.keys())
        if not self.h_kafes.get():
            self.h_kafes.set("Yok")

    def _calisanlari_tabloya_yukle(self):
        self.calisan_tablo.delete(*self.calisan_tablo.get_children())
        self._calisan_harita = {"Yok": None}
        for c in self.vt.calisanlari_listele():
            self.calisan_tablo.insert("", "end", values=(c["calisan_id"], c["ad_soyad"], c["gorev"], c["mezuniyet"], c["telefon"], c["ise_giris_tarihi"]))
            etiket = f"{c['ad_soyad']} ({c['gorev']})"
            self._calisan_harita[etiket] = c["calisan_id"]
        secenekler = list(self._calisan_harita.keys())
        self.h_calisan_cb["values"] = secenekler
        self.s_calisan_cb["values"] = secenekler
        if not self.h_calisan.get():
            self.h_calisan.set("Yok")
        if not self.s_calisan.get():
            self.s_calisan.set("Yok")

    def _hayvanlari_tabloya_yukle(self):
        self.hayvan_tablo.delete(*self.hayvan_tablo.get_children())
        for h in self.vt.hayvanlari_listele(self.f_tur.get(), self.f_durum.get()):
            self.hayvan_tablo.insert("", "end", values=(
                h["hayvan_id"], h["ad"], h["tur"], h["yas"], h["cinsiyet"],
                "Tamam" if h["asi_tamam"] else "Eksik", h["durum"],
                h["kafes_no"] or "-", h["calisan_adi"] or "-",
            ))

        self._sahiplendirme_hayvan_harita = {}
        for h in self.vt.hayvanlari_listele("Tumu", "Barinakta"):
            etiket = f"#{h['hayvan_id']} - {h['ad']} ({h['tur']})"
            self._sahiplendirme_hayvan_harita[etiket] = h["hayvan_id"]
        self.s_hayvan_cb["values"] = list(self._sahiplendirme_hayvan_harita.keys())

    def _basvuranlari_tabloya_yukle(self):
        self.basvuran_tablo.delete(*self.basvuran_tablo.get_children())
        self._sahiplendirme_basvuran_harita = {}
        for b in self.vt.basvuranlari_listele(self.b_arama.get()):
            self.basvuran_tablo.insert("", "end", values=(
                b["basvuran_id"], b["ad_soyad"], b["telefon"], b["eposta"], b["ev_tipi"],
                "Evet" if b["bahce_var"] else "Hayir",
                "Evet" if b["pencere_filesi"] else "Hayir",
                "Evet" if b["kafes_hazir"] else "Hayir",
            ))
            etiket = f"#{b['basvuran_id']} - {b['ad_soyad']} ({b['ev_tipi']})"
            self._sahiplendirme_basvuran_harita[etiket] = b["basvuran_id"]
        self.s_basvuran_cb["values"] = list(self._sahiplendirme_basvuran_harita.keys())

    def _sahiplendirmeleri_tabloya_yukle(self):
        self.sahiplendirme_tablo.delete(*self.sahiplendirme_tablo.get_children())
        for s in self.vt.sahiplendirmeleri_listele():
            self.sahiplendirme_tablo.insert("", "end", values=(
                s["islem_id"], s["hayvan_adi"], s["tur"], s["basvuran_adi"],
                s["calisan_adi"] or "-", s["basvuru_tarihi"], s["onay_durumu"], s["notlar"] or "",
            ))