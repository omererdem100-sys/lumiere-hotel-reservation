from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from datetime import date, timedelta
import calendar
import random

from PIL import Image, ImageTk, ImageOps


# ==================================================
# TAKVİM PENCERESİ
# ==================================================

class CalendarPopup(tk.Toplevel):
    """Kullanıcının takvim üzerinden tarih seçmesini sağlar."""

    def __init__(self, parent, entry, colors):
        super().__init__(parent)

        # Seçilen tarihin yazılacağı giriş alanını ve renkleri saklar.
        self.entry = entry
        self.colors = colors
        self.selected_year = date.today().year
        self.selected_month = date.today().month

        # Takvim penceresinin temel ayarları.
        self.title("Tarih Seç")
        self.geometry("320x340")
        self.resizable(False, False)
        self.configure(bg=colors["surface"])
        self.transient(parent)
        self.grab_set()
        self.create_calendar()

    def create_calendar(self):
        # Önceki takvim elemanlarını silerek yeni ayı oluşturur.
        for widget in self.winfo_children():
            widget.destroy()

        header = tk.Frame(self, bg=self.colors["surface"])
        header.pack(fill="x", padx=10, pady=12)

        # Önceki aya geçiş butonu.
        tk.Button(
            header, text="◀", command=self.previous_month,
            bg=self.colors["surface_light"], fg=self.colors["white"],
            relief="flat", cursor="hand2"
        ).pack(side="left")

        # Takvimde görüntülenen ay ve yıl.
        tk.Label(
            header,
            text=f"{calendar.month_name[self.selected_month]} {self.selected_year}",
            font=("Segoe UI", 12, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(side="left", expand=True)

        # Sonraki aya geçiş butonu.
        tk.Button(
            header, text="▶", command=self.next_month,
            bg=self.colors["surface_light"], fg=self.colors["white"],
            relief="flat", cursor="hand2"
        ).pack(side="right")

        days_frame = tk.Frame(self, bg=self.colors["surface"])
        days_frame.pack(fill="both", expand=True, padx=10)

        # Haftanın günlerini takvimin üst kısmına yerleştirir.
        weekdays = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        for column, day_name in enumerate(weekdays):
            tk.Label(
                days_frame, text=day_name,
                font=("Segoe UI", 9, "bold"),
                fg=self.colors["gold"], bg=self.colors["surface"]
            ).grid(row=0, column=column, padx=3, pady=5)

        # Seçilen ayın haftalarını ve günlerini oluşturur.
        for row, week in enumerate(
            calendar.monthcalendar(self.selected_year, self.selected_month),
            start=1
        ):
            for column, day in enumerate(week):
                if day == 0:
                    continue

                selected_date = date(self.selected_year, self.selected_month, day)
                button = tk.Button(
                    days_frame, text=str(day), width=3,
                    relief="flat", font=("Segoe UI", 9), cursor="hand2"
                )

                # Geçmiş tarihler seçilemez.
                if selected_date < date.today():
                    button.config(
                        state="disabled", bg=self.colors["surface"],
                        fg="#687386"
                    )
                else:
                    # Gelecek tarihler tıklanabilir durumdadır.
                    button.config(
                        bg=self.colors["surface_light"],
                        fg=self.colors["white"],
                        activebackground=self.colors["gold"],
                        activeforeground=self.colors["background"],
                        command=lambda d=selected_date: self.select_date(d)
                    )

                button.grid(row=row, column=column, padx=3, pady=4)

    # Takvimde bir önceki aya geçer.
    def previous_month(self):
        if self.selected_month == 1:
            self.selected_month = 12
            self.selected_year -= 1
        else:
            self.selected_month -= 1
        self.create_calendar()

    # Takvimde bir sonraki aya geçer.
    def next_month(self):
        if self.selected_month == 12:
            self.selected_month = 1
            self.selected_year += 1
        else:
            self.selected_month += 1
        self.create_calendar()

    # Kullanıcının seçtiği tarihi giriş alanına yazar.
    def select_date(self, selected_date):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, selected_date.isoformat())
        self.destroy()


# ==================================================
# MÜŞTERİ PANELİ
# ==================================================

class CustomerPanel(tk.Frame):
    """LUMIÈRE HOTEL müşteri ekranı."""

    def __init__(self, parent, hotel, colors, on_home):
        super().__init__(parent, bg=colors["background"])

        # Otel sistemi, renkler ve ana sayfaya dönüş fonksiyonunu saklar.
        self.hotel = hotel
        self.colors = colors
        self.on_home = on_home

        # Rezervasyon ve oda arama işlemlerinde kullanılacak değişkenler.
        self.check_in = None
        self.check_out = None
        self.available_rooms = []
        self.selected_room = None
        self.search_guest_count = 1

        # Görsel klasörünün yolu proje kök dizinine göre belirlenir.
        # Bu dosya ui klasöründe, görseller ise assets/images içindedir.
        self.images_root = (
            Path(__file__).resolve().parent.parent / "assets" / "images"
        )

        # Oda numarası -> seçilen görsel yolu; aynı oda aynı oturumda
        # her görüntülendiğinde aynı fotoğrafı kullanır.
        self.room_image_choices = {}

        # PhotoImage nesneleri referanssız kalıp Tkinter tarafından silinmesin.
        self.room_photo_cache = {}

        # Müşteri ekranındaki sayfaların yerleştirileceği ana alan.
        self.content = tk.Frame(self, bg=self.colors["background"])
        self.content.pack(fill="both", expand=True)
        self.show_search_page()

    # ==================================================
    # ODA FOTOĞRAFLARI
    # ==================================================

    def get_room_image(self, room):
        """Oda tipine uygun rastgele fotoğrafı yükler ve önbelleğe alır."""

        room_number = room.room_number
        room_type = str(room.room_type).strip().lower()

        # Oda için daha önce fotoğraf seçilmediyse klasörden bir fotoğraf seçer.
        if room_number not in self.room_image_choices:
            image_folder = self.images_root / room_type

            # Oda tipine ait görsel klasörünün bulunup bulunmadığını kontrol eder.
            if not image_folder.is_dir():
                print(f"Oda fotoğraf klasörü bulunamadı: {image_folder}")
                return None

            # Klasördeki JPG, JPEG ve PNG dosyalarını listeler.
            image_files = sorted(
                path for path in image_folder.iterdir()
                if path.is_file()
                and path.suffix.lower() in (".jpg", ".jpeg", ".png")
            )

            # Klasörde görsel yoksa işlem yapılmaz.
            if not image_files:
                print(f"Oda fotoğrafı bulunamadı: {image_folder}")
                return None

            # Oda için rastgele bir fotoğraf seçer ve kaydeder.
            self.room_image_choices[room_number] = random.choice(image_files)

        image_path = self.room_image_choices[room_number]

        # Fotoğraf daha önce yüklenmişse önbellekten getirir.
        if image_path in self.room_photo_cache:
            return self.room_photo_cache[image_path]

        try:
            # Fotoğrafı açar ve kartın boyutlarına uygun şekilde kırpar.
            with Image.open(image_path) as image:
                image = ImageOps.fit(
                    image.convert("RGB"),
                    (520, 220),
                    method=Image.Resampling.LANCZOS
                )
                photo = ImageTk.PhotoImage(image)

            # Yüklenen fotoğrafı önbelleğe alır.
            self.room_photo_cache[image_path] = photo
            return photo

        except (OSError, ValueError) as error:
            # Fotoğraf yüklenemezse hata mesajı verir.
            print(f"Fotoğraf yüklenemedi: {image_path} - {error}")
            return None

    def create_room_image(self, parent, room):
        """Oda kartının üst bölümüne fotoğraf veya yedek alan ekler."""

        photo = self.get_room_image(room)

        # Fotoğraf başarıyla yüklendiyse kartta gösterir.
        if photo is not None:
            image_label = tk.Label(
                parent,
                image=photo,
                bg=self.colors["surface"],
                borderwidth=0
            )
            image_label.image = photo
            image_label.pack(fill="x", padx=12, pady=(12, 5))
        else:
            # Fotoğraf bulunamazsa boş görsel alanı oluşturur.
            tk.Label(
                parent,
                text="ROOM IMAGE",
                font=("Segoe UI", 10, "bold"),
                fg=self.colors["muted"],
                bg=self.colors["surface_light"],
                height=7
            ).pack(fill="x", padx=12, pady=(12, 5))

    # ==================================================
    # ORTAK TASARIM YARDIMCILARI
    # ==================================================

    def clear_page(self):
        # Sayfa değişirken önceki sayfanın fare kaydırma bağlantılarını kaldırır.
        self.unbind_all("<MouseWheel>")
        self.unbind_all("<Button-4>")
        self.unbind_all("<Button-5>")

        # İçerik alanındaki eski bileşenleri temizler.
        for widget in self.content.winfo_children():
            widget.destroy()

    def create_header(self, back_command=None, back_text="Ana Sayfa"):
        # Tüm müşteri sayfalarında kullanılan üst başlığı oluşturur.
        header = tk.Frame(self.content, bg=self.colors["background"])
        header.pack(fill="x", padx=55, pady=(25, 15))

        tk.Label(
            header, text="LUMIÈRE",
            font=("Georgia", 25, "bold"),
            fg=self.colors["gold"], bg=self.colors["background"]
        ).pack(side="left")

        tk.Label(
            header, text="  |  LUXURY HOTEL EXPERIENCE",
            font=("Segoe UI", 8, "bold"),
            fg=self.colors["muted"], bg=self.colors["background"]
        ).pack(side="left", padx=8, pady=(10, 0))

        # Geri butonu, belirtilen sayfaya veya ana ekrana döner.
        tk.Button(
            header,
            text=f"← {back_text}",
            command=back_command if back_command else self.on_home,
            bg=self.colors["surface_light"],
            fg=self.colors["white"],
            activebackground=self.colors["gold"],
            activeforeground=self.colors["background"],
            relief="flat", cursor="hand2",
            font=("Segoe UI", 9, "bold"), padx=18, pady=10
        ).pack(side="right")
        return header

    def create_button(self, parent, text, command, primary=True):
        # Uygulamadaki butonların ortak görünümünü belirler.
        background = self.colors["gold"] if primary else self.colors["surface_light"]
        foreground = self.colors["background"] if primary else self.colors["white"]

        return tk.Button(
            parent, text=text, command=command,
            bg=background, fg=foreground,
            activebackground=background, activeforeground=foreground,
            relief="flat", cursor="hand2",
            font=("Segoe UI", 10, "bold"), padx=20, pady=12
        )

    def create_entry(self, parent, label, default_value=""):
        # Başlık ve metin giriş alanından oluşan form bileşeni oluşturur.
        field = tk.Frame(parent, bg=self.colors["surface"])

        tk.Label(
            field, text=label,
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", pady=(0, 8))

        entry = tk.Entry(
            field, bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat", font=("Segoe UI", 11), bd=0
        )
        if default_value:
            entry.insert(0, default_value)
        entry.pack(fill="x", ipady=12)
        return field, entry

    def create_date_entry(self, parent, label, default_value):
        # Tarih giriş alanını ve takvim açma butonunu oluşturur.
        field = tk.Frame(parent, bg=self.colors["surface"])

        tk.Label(
            field, text=label,
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", pady=(0, 8))

        input_frame = tk.Frame(field, bg=self.colors["surface_light"])
        input_frame.pack(fill="x")

        entry = tk.Entry(
            input_frame, bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat", font=("Segoe UI", 11), bd=0
        )
        entry.insert(0, default_value)
        entry.pack(side="left", fill="x", expand=True, ipady=12, padx=8)

        # Takvim butonuna basıldığında tarih seçme penceresini açar.
        tk.Button(
            input_frame, text="📅", font=("Segoe UI", 12),
            bg=self.colors["surface_light"], fg=self.colors["gold"],
            activebackground=self.colors["surface_light"],
            relief="flat", cursor="hand2",
            command=lambda: CalendarPopup(self, entry, self.colors)
        ).pack(side="right", padx=8)

        return field, entry

    def create_title(self, title, description):
        # Sayfa başlığı ve açıklamasını oluşturur.
        tk.Label(
            self.content, text=title,
            font=("Georgia", 29, "bold"),
            fg=self.colors["white"], bg=self.colors["background"]
        ).pack(pady=(25, 8))

        tk.Label(
            self.content, text=description,
            font=("Segoe UI", 10),
            fg=self.colors["muted"], bg=self.colors["background"]
        ).pack(pady=(0, 25))

    def create_footer(self):
        # Sayfaların alt kısmında görünen marka bilgisini oluşturur.
        tk.Label(
            self.content,
            text="L U M I È R E   H O T E L     •     © 2026",
            font=("Segoe UI", 8),
            fg=self.colors["muted"], bg=self.colors["background"]
        ).pack(side="bottom", pady=15)

    def create_summary_line(self, parent, title, value):
        # Rezervasyon özetindeki başlık ve değer satırını oluşturur.
        line = tk.Frame(parent, bg=self.colors["surface"])
        line.pack(fill="x", padx=22, pady=7)

        tk.Label(
            line, text=title,
            font=("Segoe UI", 8, "bold"),
            fg=self.colors["muted"], bg=self.colors["surface"]
        ).pack(side="left")

        tk.Label(
            line, text=value,
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["white"], bg=self.colors["surface"]
        ).pack(side="right")

    # ==================================================
    # 1. AŞAMA: TARİH SEÇİMİ VE ODA ARAMA
    # ==================================================

    def show_search_page(self):
        # Müşterinin tarih ve misafir sayısı girdiği ilk ekranı açar.
        self.clear_page()
        self.create_header()

        self.create_title(
            "A Stay Beyond Expectations",
            "LUMIÈRE HOTEL ayrıcalığında konaklamanızı planlayın."
        )

        search_card = tk.Frame(
            self.content, bg=self.colors["surface"],
            highlightbackground="#34445A", highlightthickness=1
        )
        search_card.pack(fill="x", padx=110, pady=15)

        tk.Label(
            search_card, text="KONAKLAMA TARİHLERİ",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", padx=30, pady=(25, 15))

        fields = tk.Frame(search_card, bg=self.colors["surface"])
        fields.pack(fill="x", padx=20, pady=(0, 20))

        # Varsayılan giriş tarihi bugünden 7, çıkış tarihi 10 gün sonrasıdır.
        default_check_in = (date.today() + timedelta(days=7)).isoformat()
        default_check_out = (date.today() + timedelta(days=10)).isoformat()

        check_in_field, self.check_in_entry = self.create_date_entry(
            fields, "GİRİŞ TARİHİ (YYYY-AA-GG)", default_check_in
        )
        check_in_field.grid(row=0, column=0, sticky="ew", padx=10)

        check_out_field, self.check_out_entry = self.create_date_entry(
            fields, "ÇIKIŞ TARİHİ (YYYY-AA-GG)", default_check_out
        )
        check_out_field.grid(row=0, column=1, sticky="ew", padx=10)

        # Oda aramasından önce misafir sayısının belirlenmesini sağlar.
        guest_field = tk.Frame(fields, bg=self.colors["surface"])

        tk.Label(
            guest_field,
            text="MİSAFİR SAYISI",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(anchor="w", pady=(0, 8))

        self.search_guest_count_var = tk.StringVar(
            value=str(self.search_guest_count)
        )

        # Sistemdeki en yüksek kapasiteli odayı bulur.
        max_capacity = max(
            (room.capacity for room in self.hotel.get_rooms()),
            default=1
        )

        # Misafir sayısının artırılıp azaltılabileceği alan.
        guest_spinbox = tk.Spinbox(
            guest_field,
            from_=1,
            to=max_capacity,
            textvariable=self.search_guest_count_var,
            bg=self.colors["surface_light"],
            fg=self.colors["white"],
            buttonbackground=self.colors["gold"],
            insertbackground=self.colors["white"],
            relief="flat",
            font=("Segoe UI", 11),
            width=8
        )
        guest_spinbox.pack(fill="x", ipady=12)
        guest_field.grid(row=0, column=2, sticky="ew", padx=10)

        fields.columnconfigure(0, weight=1)
        fields.columnconfigure(1, weight=1)
        fields.columnconfigure(2, weight=1)

        # Girilen bilgilere göre müsait odaları arar.
        self.create_button(
            search_card, "MÜSAİT ODALARI KEŞFET  →", self.search_rooms
        ).pack(fill="x", padx=30, pady=(5, 15))

        # Rezervasyon numarasıyla sorgulama ekranına geçer.
        self.create_button(
            search_card, "REZERVASYON SORGULA",
            self.show_lookup_page, primary=False
        ).pack(fill="x", padx=30, pady=(0, 25))

        tk.Label(
            self.content,
            text="EXCLUSIVE COMFORT  •  PERSONALIZED SERVICE  •  TIMELESS ELEGANCE",
            font=("Segoe UI", 9),
            fg=self.colors["gold"], bg=self.colors["background"]
        ).pack(pady=30)

        self.create_footer()

    def search_rooms(self):
        # Girilen tarih ve misafir bilgilerini kontrol eder.
        try:
            check_in = date.fromisoformat(self.check_in_entry.get().strip())
            check_out = date.fromisoformat(self.check_out_entry.get().strip())
            guest_count = int(self.search_guest_count_var.get())

            # Geçmiş tarih, yanlış tarih sırası ve geçersiz kişi sayısını engeller.
            if check_in < date.today():
                raise ValueError("Geçmiş bir tarihe rezervasyon yapılamaz.")
            if check_out <= check_in:
                raise ValueError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")
            if guest_count < 1:
                raise ValueError("Misafir sayısı en az 1 olmalıdır.")

        except ValueError as error:
            # Hatalı girişlerde kullanıcıya uyarı gösterir.
            messagebox.showerror("Arama Bilgisi Hatalı", str(error))
            return

        # Geçerli arama bilgilerini sınıf değişkenlerine aktarır.
        self.check_in = check_in
        self.check_out = check_out
        self.search_guest_count = guest_count
        self.available_rooms = []

        # Bütün odaları dolaşarak kapasite ve tarih uygunluğunu kontrol eder.
        for room in self.hotel.get_rooms():
            # Kapasitesi yetersiz odaları tarih kontrolüne geçmeden ele.
            if room.capacity < guest_count:
                continue

            # Oda seçilen tarihlerde müsaitse listeye ekler.
            if self.hotel.is_room_available(room.room_number, check_in, check_out):
                self.available_rooms.append(room)

        # Uygun oda bulunamazsa kullanıcıya bilgi verir.
        if not self.available_rooms:
            messagebox.showinfo(
                "Oda Bulunamadı",
                f"{guest_count} kişilik konaklama için "
                "seçtiğiniz tarihlerde uygun oda bulunamadı."
            )
            return

        # Uygun odalar bulunduğunda oda seçim ekranına geçer.
        self.show_rooms_page()

    # ==================================================
    # 2. AŞAMA: ODA SEÇİMİ
    # ==================================================

    def show_rooms_page(self):
        # Arama sonucunda bulunan odaları kartlar halinde gösterir.
        self.clear_page()
        self.create_header(
            back_command=self.show_search_page,
            back_text="Tarihleri Değiştir"
        )
        self.create_title(
            "Discover Your Room",
            "Konaklamanız için özenle hazırlanan odalarımızı keşfedin."
        )

        # Seçilen giriş ve çıkış tarihlerini gösterir.
        date_info = tk.Frame(self.content, bg=self.colors["surface"])
        date_info.pack(fill="x", padx=65, pady=(0, 20))

        tk.Label(
            date_info,
            text=f"GİRİŞ  {self.check_in.strftime('%d.%m.%Y')}",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(side="left", padx=25, pady=15)

        tk.Label(
            date_info,
            text=f"ÇIKIŞ  {self.check_out.strftime('%d.%m.%Y')}",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(side="left", padx=25, pady=15)

        # Oda kartları için kaydırılabilir bir alan oluşturur.
        scroll_area = tk.Frame(self.content, bg=self.colors["background"])
        scroll_area.pack(fill="both", expand=True, padx=65, pady=5)

        room_canvas = tk.Canvas(
            scroll_area, bg=self.colors["background"],
            highlightthickness=0, borderwidth=0
        )
        room_scrollbar = tk.Scrollbar(
            scroll_area, orient="vertical",
            command=room_canvas.yview,
            bg=self.colors["surface_light"],
            troughcolor=self.colors["background"],
            activebackground=self.colors["gold"]
        )
        room_canvas.configure(yscrollcommand=room_scrollbar.set)
        room_scrollbar.pack(side="right", fill="y")
        room_canvas.pack(side="left", fill="both", expand=True)

        room_container = tk.Frame(room_canvas, bg=self.colors["background"])
        canvas_window = room_canvas.create_window(
            (0, 0), window=room_container, anchor="nw"
        )

        # İçerik büyüdükçe kaydırma alanının sınırlarını günceller.
        def update_scroll_region(event=None):
            room_canvas.configure(scrollregion=room_canvas.bbox("all"))

        room_container.bind("<Configure>", update_scroll_region)

        # Pencere genişlediğinde oda kartlarının bulunduğu alanı da genişletir.
        def resize_room_container(event):
            room_canvas.itemconfigure(canvas_window, width=event.width)

        room_canvas.bind("<Configure>", resize_room_container)

        # Fare tekerleğiyle oda listesinde yukarı ve aşağı hareket etmeyi sağlar.
        def scroll_rooms(event):
            widget = self.winfo_containing(event.x_root, event.y_root)
            current = widget
            inside_room_list = False

            # Fare imlecinin oda listesinin üzerinde olup olmadığını kontrol eder.
            while current is not None:
                if current == room_canvas or current == room_container:
                    inside_room_list = True
                    break
                current = getattr(current, "master", None)

            if not inside_room_list:
                return

            # Farklı işletim sistemlerinin fare kaydırma olaylarını yönetir.
            if getattr(event, "num", None) == 4:
                room_canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                room_canvas.yview_scroll(1, "units")
            elif getattr(event, "delta", 0):
                amount = int(-event.delta / 120)
                if amount:
                    room_canvas.yview_scroll(amount, "units")

        self.bind_all("<MouseWheel>", scroll_rooms)
        self.bind_all("<Button-4>", scroll_rooms)
        self.bind_all("<Button-5>", scroll_rooms)

        # Müsait odaları ikişerli sütunlar halinde ekrana yerleştirir.
        for index, room in enumerate(self.available_rooms):
            row = index // 2
            column = index % 2

            card = tk.Frame(
                room_container, bg=self.colors["surface"],
                highlightbackground="#34445A", highlightthickness=1
            )
            card.grid(
                row=row, column=column,
                sticky="nsew", padx=10, pady=10
            )

            # Fotoğraf, oda numarası ve diğer bilgilerden önce gösterilir.
            self.create_room_image(card, room)

            tk.Label(
                card, text=f"ROOM  {room.room_number}",
                font=("Segoe UI", 9, "bold"),
                fg=self.colors["gold"], bg=self.colors["surface"]
            ).pack(anchor="w", padx=22, pady=(10, 5))

            tk.Label(
                card, text=room.room_type.upper(),
                font=("Georgia", 21, "bold"),
                fg=self.colors["white"], bg=self.colors["surface"]
            ).pack(anchor="w", padx=22, pady=5)

            tk.Label(
                card, text=f"En fazla {room.capacity} misafir",
                font=("Segoe UI", 10),
                fg=self.colors["muted"], bg=self.colors["surface"]
            ).pack(anchor="w", padx=22, pady=5)

            tk.Label(
                card, text=f"{room.price_per_night:,.2f} TL",
                font=("Georgia", 17, "bold"),
                fg=self.colors["gold"], bg=self.colors["surface"]
            ).pack(anchor="w", padx=22, pady=(8, 12))

            # Her oda butonu, kendi odasını rezervasyon ekranına gönderir.
            self.create_button(
                card, "BU ODAYI SEÇ  →",
                lambda selected_room=room: self.show_reservation_page(selected_room)
            ).pack(fill="x", padx=22, pady=(0, 20))

        room_container.columnconfigure(0, weight=1)
        room_container.columnconfigure(1, weight=1)
        self.create_footer()

    # ==================================================
    # 3. AŞAMA: REZERVASYON OLUŞTURMA
    # ==================================================

    def show_reservation_page(self, room):
        # Kullanıcının seçtiği odayı saklar ve rezervasyon formunu açar.
        self.selected_room = room
        self.clear_page()
        self.create_header(
            back_command=self.show_rooms_page,
            back_text="Odalara Dön"
        )
        self.create_title(
            "Complete Your Reservation",
            "Konaklamanızı tamamlamak için misafir bilgilerinizi girin."
        )

        # Form ve rezervasyon özetinin yan yana yerleşeceği ana alan.
        main_area = tk.Frame(self.content, bg=self.colors["background"])
        main_area.pack(fill="both", expand=True, padx=65, pady=5)
        main_area.columnconfigure(0, weight=3)
        main_area.columnconfigure(1, weight=2)

        # Müşteri bilgilerinin girileceği form kartı.
        form_card = tk.Frame(
            main_area, bg=self.colors["surface"],
            highlightbackground="#34445A", highlightthickness=1
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=5)

        tk.Label(
            form_card, text="MİSAFİR BİLGİLERİ",
            font=("Segoe UI", 11, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", padx=25, pady=(22, 18))

        # Müşterinin ad, soyad ve telefon bilgilerini alır.
        first_name_field, self.first_name_entry = self.create_entry(form_card, "AD")
        first_name_field.pack(fill="x", padx=25, pady=8)

        last_name_field, self.last_name_entry = self.create_entry(form_card, "SOYAD")
        last_name_field.pack(fill="x", padx=25, pady=8)

        phone_field, self.phone_entry = self.create_entry(form_card, "TELEFON NUMARASI")
        phone_field.pack(fill="x", padx=25, pady=8)

        # Seçilen odanın kapasitesine uygun misafir sayısını belirler.
        tk.Label(
            form_card, text="MİSAFİR SAYISI",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", padx=25, pady=(12, 7))

        self.guest_count_var = tk.StringVar(
            value=str(self.search_guest_count)
        )
        guest_spinbox = tk.Spinbox(
            form_card, from_=1, to=room.capacity,
            textvariable=self.guest_count_var,
            bg=self.colors["surface_light"], fg=self.colors["white"],
            buttonbackground=self.colors["gold"],
            insertbackground=self.colors["white"],
            relief="flat", font=("Segoe UI", 11), width=8,
            command=self.update_total
        )
        guest_spinbox.pack(anchor="w", padx=25, ipady=8)

        # Misafir sayısı değiştiğinde toplam tutarın yeniden hesaplanmasını sağlar.
        self.guest_count_var.trace_add("write", lambda *_: self.update_total())

        # Rezervasyon bilgilerinin özetleneceği kart.
        summary_card = tk.Frame(
            main_area, bg=self.colors["surface"],
            highlightbackground="#34445A", highlightthickness=1
        )
        summary_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0), pady=5)

        tk.Label(
            summary_card, text="REZERVASYON ÖZETİ",
            font=("Segoe UI", 11, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", padx=22, pady=(22, 20))

        # Seçilen oda ve konaklama tarihlerini özet olarak gösterir.
        self.create_summary_line(summary_card, "ODA", f"{room.room_type} / {room.room_number}")
        self.create_summary_line(summary_card, "GİRİŞ", self.check_in.strftime("%d.%m.%Y"))
        self.create_summary_line(summary_card, "ÇIKIŞ", self.check_out.strftime("%d.%m.%Y"))
        self.create_summary_line(
            summary_card, "GECE SAYISI",
            str((self.check_out - self.check_in).days)
        )
        self.create_summary_line(
            summary_card, "GECELİK ÜCRET",
            f"{room.price_per_night:,.2f} TL"
        )

        tk.Frame(summary_card, bg="#34445A", height=1).pack(
            fill="x", padx=22, pady=15
        )
        tk.Label(
            summary_card, text="TOPLAM TUTAR",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"], bg=self.colors["surface"]
        ).pack(anchor="w", padx=22)

        # Hesaplanan toplam fiyatın gösterileceği etiket.
        self.total_price_label = tk.Label(
            summary_card, text="",
            font=("Georgia", 22, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        )
        self.total_price_label.pack(anchor="w", padx=22, pady=(5, 15))
        self.update_total()

        # Girilen bilgileri kullanarak rezervasyonu tamamlar.
        self.create_button(
            summary_card, "REZERVASYONU TAMAMLA  →",
            self.confirm_reservation
        ).pack(fill="x", padx=22, pady=(5, 22))

        self.create_footer()

    def update_total(self):
        # Misafir sayısı ücreti değiştirmez; fiyat oda ve gece sayısına bağlıdır.
        if self.selected_room is None or self.check_in is None or self.check_out is None:
            return

        # Gece sayısını bulur ve oda ücretini gece sayısıyla çarpar.
        nights = (self.check_out - self.check_in).days
        total = self.selected_room.price_per_night * nights

        # Hesaplanan fiyatı ekranda günceller.
        if hasattr(self, "total_price_label") and self.total_price_label.winfo_exists():
            self.total_price_label.config(text=f"{total:,.2f} TL")

    def confirm_reservation(self):
        # Formdan müşteri bilgilerini ve misafir sayısını alır.
        try:
            first_name = self.first_name_entry.get().strip()
            last_name = self.last_name_entry.get().strip()
            phone = self.phone_entry.get().strip()
            guest_count = int(self.guest_count_var.get())

            # Zorunlu alanların boş bırakılmasını engeller.
            if not first_name or not last_name or not phone:
                raise ValueError("Lütfen ad, soyad ve telefon bilgilerini doldurun.")

            # Misafir sayısının oda kapasitesine uygunluğunu kontrol eder.
            if guest_count < 1 or guest_count > self.selected_room.capacity:
                raise ValueError("Misafir sayısı seçilen odanın kapasitesine uygun değil.")

            # Otel sınıfının rezervasyon oluşturma metodunu çağırır.
            reservation = self.hotel.create_reservation(
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                room_number=self.selected_room.room_number,
                check_in=self.check_in,
                check_out=self.check_out,
                guest_count=guest_count
            )

            # Rezervasyon başarıyla oluşturulduğunda onay ekranını açar.
            self.show_confirmation(reservation)

        except (ValueError, KeyError) as error:
            # Beklenen veri hatalarını kullanıcıya gösterir.
            messagebox.showerror("Rezervasyon Bilgisi", str(error))
        except Exception as error:
            # Diğer beklenmeyen hataları yakalar.
            messagebox.showerror("İşlem Gerçekleştirilemedi", str(error))

    # ==================================================
    # 4. AŞAMA: REZERVASYON SORGULAMA VE İPTAL
    # ==================================================

    def show_lookup_page(self):
        # Rezervasyon numarasıyla sorgulama yapılacak ekranı açar.
        self.clear_page()
        self.create_header(
            back_command=self.show_search_page,
            back_text="Ana Ekrana Dön"
        )
        self.create_title(
            "Reservation Lookup",
            "Rezervasyon numaranızı girerek konaklama bilgilerinizi görüntüleyin."
        )

        lookup_card = tk.Frame(
            self.content, bg=self.colors["surface"],
            highlightbackground="#34445A", highlightthickness=1
        )
        lookup_card.pack(fill="x", padx=180, pady=15)

        tk.Label(
            lookup_card, text="REZERVASYON NUMARASI",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(anchor="w", padx=30, pady=(25, 12))

        # Kullanıcıdan rezervasyon numarasını alır.
        self.reservation_id_entry = tk.Entry(
            lookup_card, bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat", font=("Segoe UI", 13), bd=0
        )
        self.reservation_id_entry.pack(fill="x", padx=30, ipady=13)
        self.reservation_id_entry.insert(0, "RES-1001")

        self.create_button(
            lookup_card, "REZERVASYONU SORGULA  →",
            self.lookup_reservation
        ).pack(fill="x", padx=30, pady=(18, 25))

        tk.Label(
            self.content,
            text="Rezervasyon numaranız, rezervasyon tamamlandığında size gösterilir.",
            font=("Segoe UI", 9),
            fg=self.colors["muted"], bg=self.colors["background"]
        ).pack(pady=15)
        self.create_footer()

    def lookup_reservation(self):
        # Girilen rezervasyon numarasını temizler ve büyük harfe dönüştürür.
        reservation_id = self.reservation_id_entry.get().strip().upper()

        # Numara girilmediyse sorgulama yapılmaz.
        if not reservation_id:
            messagebox.showwarning("Eksik Bilgi", "Lütfen rezervasyon numaranızı girin.")
            return

        # Otel sisteminde ilgili rezervasyonu arar.
        reservation = self.hotel.get_reservation(reservation_id)

        # Rezervasyon bulunamazsa hata mesajı gösterir.
        if reservation is None:
            messagebox.showerror(
                "Rezervasyon Bulunamadı",
                "Bu numarayla eşleşen bir rezervasyon bulunamadı."
            )
            return

        # Rezervasyon bulunduğunda detay ekranına geçer.
        self.show_reservation_details(reservation)

    def show_reservation_details(self, reservation):
        # Seçilen rezervasyonun tüm bilgilerini görüntüler.
        self.clear_page()
        self.create_header(
            back_command=self.show_lookup_page,
            back_text="Sorgulamaya Dön"
        )
        self.create_title(
            "Reservation Details",
            "Rezervasyonunuza ait kayıtlı bilgiler aşağıdadır."
        )

        details_card = tk.Frame(
            self.content, bg=self.colors["surface"],
            highlightbackground="#34445A", highlightthickness=1
        )
        details_card.pack(fill="x", padx=180, pady=5)

        tk.Label(
            details_card, text="REZERVASYON NUMARASI",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"], bg=self.colors["surface"]
        ).pack(pady=(22, 5))

        tk.Label(
            details_card, text=reservation.reservation_id,
            font=("Georgia", 23, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(pady=(0, 15))

        # Rezervasyonun bağlı olduğu müşteriyi müşteri listesinden bulur.
        customer = next(
            (
                item for item in self.hotel.get_customers()
                if item.customer_id == reservation.customer_id
            ),
            None
        )

        # Müşteri kaydı bulunduysa adını ve telefonunu gösterir.
        if customer is not None:
            self.create_summary_line(details_card, "MÜŞTERİ", customer.full_name)
            self.create_summary_line(details_card, "TELEFON", customer.phone)

        self.create_summary_line(
            details_card, "ODA NUMARASI", str(reservation.room_number)
        )

        # Oda numarasına göre odanın tipini bulur.
        room = self.hotel.get_room(reservation.room_number)
        if room is not None:
            self.create_summary_line(details_card, "ODA TİPİ", room.room_type)

        # Rezervasyonun tarih, kişi ve ücret bilgilerini gösterir.
        self.create_summary_line(
            details_card, "GİRİŞ TARİHİ",
            reservation.check_in.strftime("%d.%m.%Y")
        )
        self.create_summary_line(
            details_card, "ÇIKIŞ TARİHİ",
            reservation.check_out.strftime("%d.%m.%Y")
        )
        self.create_summary_line(
            details_card, "GECE SAYISI", str(reservation.nights)
        )
        self.create_summary_line(
            details_card, "MİSAFİR SAYISI", str(reservation.guest_count)
        )
        self.create_summary_line(
            details_card, "GECELİK ÜCRET",
            f"{reservation.price_per_night:,.2f} TL"
        )
        self.create_summary_line(
            details_card, "TOPLAM TUTAR",
            f"{reservation.total_price:,.2f} TL"
        )

        # Rezervasyonun aktif veya iptal edilmiş olmasına göre durum belirler.
        is_active = reservation.status == "active"
        status_text = "AKTİF" if is_active else "İPTAL EDİLDİ"
        status_color = self.colors["gold"] if is_active else "#E07070"

        tk.Label(
            details_card, text=f"REZERVASYON DURUMU: {status_text}",
            font=("Segoe UI", 10, "bold"),
            fg=status_color, bg=self.colors["surface"]
        ).pack(pady=(15, 18))

        # Sadece aktif rezervasyonlar için iptal butonunu gösterir.
        if is_active:
            self.create_button(
                details_card, "REZERVASYONU İPTAL ET",
                lambda: self.cancel_customer_reservation(reservation.reservation_id),
                primary=False
            ).pack(fill="x", padx=22, pady=(0, 22))

        self.create_button(
            self.content, "YENİ BİR SORGULAMA YAP",
            self.show_lookup_page, primary=False
        ).pack(pady=18)
        self.create_footer()

    def cancel_customer_reservation(self, reservation_id):
        # İptal işleminden önce kullanıcıdan onay alır.
        answer = messagebox.askyesno(
            "Rezervasyon İptali",
            "Bu rezervasyonu iptal etmek istediğinizden emin misiniz?"
        )
        if not answer:
            return

        try:
            # Otel sistemindeki rezervasyon iptal metodunu çalıştırır.
            reservation = self.hotel.cancel_reservation(reservation_id)
            messagebox.showinfo("İşlem Başarılı", "Rezervasyonunuz iptal edildi.")

            # İptal sonrası güncel rezervasyon bilgilerini yeniden gösterir.
            self.show_reservation_details(reservation)
        except ValueError as error:
            messagebox.showerror("İptal Edilemedi", str(error))

    # ==================================================
    # 5. AŞAMA: REZERVASYON ONAY EKRANI
    # ==================================================

    def show_confirmation(self, reservation):
        # Rezervasyon başarıyla oluşturulduğunda onay sayfasını açar.
        self.clear_page()
        self.create_header()

        tk.Label(
            self.content, text="✓",
            font=("Segoe UI", 55, "bold"),
            fg=self.colors["gold"], bg=self.colors["background"]
        ).pack(pady=(30, 5))

        tk.Label(
            self.content, text="Your Stay Is Confirmed",
            font=("Georgia", 29, "bold"),
            fg=self.colors["white"], bg=self.colors["background"]
        ).pack(pady=8)

        tk.Label(
            self.content,
            text="Rezervasyonunuz başarıyla oluşturuldu. Sizi ağırlamaktan mutluluk duyarız.",
            font=("Segoe UI", 10),
            fg=self.colors["muted"], bg=self.colors["background"]
        ).pack(pady=(0, 25))

        # Rezervasyon numarasının ve özet bilgilerinin gösterileceği kart.
        confirmation_card = tk.Frame(
            self.content, bg=self.colors["surface"],
            highlightbackground=self.colors["gold"], highlightthickness=1
        )
        confirmation_card.pack(padx=220, fill="x", pady=5)

        tk.Label(
            confirmation_card, text="REZERVASYON NUMARANIZ",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"], bg=self.colors["surface"]
        ).pack(pady=(25, 8))

        # Sistemin oluşturduğu benzersiz rezervasyon numarasını gösterir.
        tk.Label(
            confirmation_card, text=reservation.reservation_id,
            font=("Georgia", 27, "bold"),
            fg=self.colors["gold"], bg=self.colors["surface"]
        ).pack(pady=(0, 20))

        # Tamamlanan rezervasyonun temel bilgilerini listeler.
        self.create_summary_line(
            confirmation_card, "ODA NUMARASI", str(reservation.room_number)
        )
        self.create_summary_line(
            confirmation_card, "GİRİŞ TARİHİ",
            reservation.check_in.strftime("%d.%m.%Y")
        )
        self.create_summary_line(
            confirmation_card, "ÇIKIŞ TARİHİ",
            reservation.check_out.strftime("%d.%m.%Y")
        )
        self.create_summary_line(
            confirmation_card, "MİSAFİR SAYISI", str(reservation.guest_count)
        )
        self.create_summary_line(
            confirmation_card, "TOPLAM TUTAR",
            f"{reservation.total_price:,.2f} TL"
        )

        # Kullanıcının yeni oluşturulan rezervasyonun detaylarına gitmesini sağlar.
        self.create_button(
            self.content, "REZERVASYONUMU GÖRÜNTÜLE",
            lambda: self.show_reservation_details(reservation)
        ).pack(pady=(20, 8))

        # Ana sayfaya geri döner.
        self.create_button(
            self.content, "ANA SAYFAYA DÖN",
            self.on_home, primary=False
        ).pack(pady=8)

        self.create_footer()