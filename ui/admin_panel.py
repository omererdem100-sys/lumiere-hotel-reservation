
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime, timedelta
import calendar
import webbrowser
import html

from models.room import Room


# ==================================================
# TARİH SEÇİCİ
# ==================================================
# Yönetici panelinde tarihleri takvim üzerinden seçmemizi sağlar.
# Kullanıcı tarihleri elle yazmak yerine takvimden seçebilir.
# ==================================================

class AdminDatePicker(tk.Toplevel):
    """Yönetici rezervasyon ekranı için tıklanabilir tarih seçici."""

    # Takvimde gösterilecek ayların Türkçe isimleri.
    MONTHS = [
        "", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
        "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"
    ]

    def __init__(self, parent, colors, initial_date, min_date, on_select):
        super().__init__(parent)

        # Takvim penceresinin kullanacağı renkleri ve tarih bilgilerini saklıyoruz.
        self.colors = colors
        self.min_date = min_date
        self.on_select = on_select
        self.selected_year = initial_date.year
        self.selected_month = initial_date.month

        # Takvim penceresinin temel özelliklerini ayarlıyoruz.
        self.title("Tarih Seç")
        self.geometry("340x360")
        self.resizable(False, False)
        self.configure(bg=colors["surface"])
        self.transient(parent)

        # Takvimi ana pencerenin ortasında açıp modal hale getiriyoruz.
        self.center_on_parent(parent)
        self.grab_set()

        # Takvim arayüzünü oluşturuyoruz.
        self.create_calendar()

    def center_on_parent(self, parent):
        # Pencere ölçülerini güncelleyerek merkez konumunu hesaplıyoruz.
        self.update_idletasks()
        parent.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def create_calendar(self):
        # Ay değiştiğinde eski takvim bileşenlerini temizliyoruz.
        for widget in self.winfo_children():
            widget.destroy()

        header = tk.Frame(self, bg=self.colors["surface"])
        header.pack(fill="x", padx=12, pady=14)

        # Önceki aya geçiş butonu.
        tk.Button(
            header, text="◀", command=self.previous_month,
            bg=self.colors["surface_light"], fg=self.colors["white"],
            relief="flat", cursor="hand2"
        ).pack(side="left")

        # Seçili ayın ve yılın başlığını gösteriyoruz.
        tk.Label(
            header,
            text=f"{self.MONTHS[self.selected_month]} {self.selected_year}",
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
        days_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Haftanın günlerini takvimin üst kısmında gösteriyoruz.
        weekdays = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        for column, name in enumerate(weekdays):
            tk.Label(
                days_frame, text=name, font=("Segoe UI", 9, "bold"),
                fg=self.colors["gold"], bg=self.colors["surface"]
            ).grid(row=0, column=column, padx=3, pady=6)

        # Seçilen ayın günlerini haftalara bölerek takvime yerleştiriyoruz.
        for row, week in enumerate(
            calendar.monthcalendar(self.selected_year, self.selected_month), start=1
        ):
            for column, day in enumerate(week):
                if not day:
                    continue

                selected = date(self.selected_year, self.selected_month, day)

                # Her gün için tıklanabilir bir buton oluşturuyoruz.
                button = tk.Button(
                    days_frame, text=str(day), width=3, relief="flat",
                    font=("Segoe UI", 9), cursor="hand2"
                )

                # Minimum tarihten önceki günlerin seçilmesini engelliyoruz.
                if selected < self.min_date:
                    button.configure(
                        state="disabled", bg=self.colors["surface"], fg="#687386"
                    )
                else:
                    button.configure(
                        bg=self.colors["surface_light"], fg=self.colors["white"],
                        activebackground=self.colors["gold"],
                        activeforeground=self.colors["background"],
                        # lambda ile tıklanan günün tarihini fonksiyona iletiyoruz.
                        command=lambda chosen=selected: self.choose(chosen)
                    )

                button.grid(row=row, column=column, padx=3, pady=4)

    def previous_month(self):
        # Ocak ayındaysak bir önceki yılın Aralık ayına geçiyoruz.
        if self.selected_month == 1:
            self.selected_month = 12
            self.selected_year -= 1
        else:
            self.selected_month -= 1

        # Yeni aya göre takvimi tekrar çiziyoruz.
        self.create_calendar()

    def next_month(self):
        # Aralık ayındaysak sonraki yılın Ocak ayına geçiyoruz.
        if self.selected_month == 12:
            self.selected_month = 1
            self.selected_year += 1
        else:
            self.selected_month += 1

        # Yeni aya göre takvimi tekrar çiziyoruz.
        self.create_calendar()

    def choose(self, selected_date):
        # Seçilen tarihi ana pencereye iletiyoruz ve takvimi kapatıyoruz.
        self.on_select(selected_date)
        self.destroy()


# ==================================================
# YÖNETİCİ PANELİ
# ==================================================
# Oda, rezervasyon, müşteri ve raporlama işlemlerini yönetir.
# ==================================================

class AdminPanel(tk.Frame):
    """LUMIÈRE HOTEL yönetici paneli."""

    def __init__(self, parent, hotel, colors, on_home):
        super().__init__(parent, bg=colors["background"])

        # Ana sistem nesnesini, renkleri ve ana sayfaya dönüş fonksiyonunu alıyoruz.
        self.hotel = hotel
        self.colors = colors
        self.on_home = on_home
        self.logged_in = False

        # Sabit oda tipleri, kapasiteleri ve fiyatları
        self.room_types = {
            "Standard": {"capacity": 2, "price": 2500},
            "Deluxe": {"capacity": 3, "price": 4000},
            "Suite": {"capacity": 4, "price": 6500}
        }

        # Arayüz stillerini hazırlayıp giriş ekranını açıyoruz.
        self.configure_styles()
        self.show_login_page()

    # ==================================================
    # TASARIM VE ORTAK METOTLAR
    # ==================================================

    def configure_styles(self):
        # ttk bileşenlerinin görünümünü ve renklerini ayarlıyoruz.
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=self.colors["surface"],
            foreground=self.colors["white"],
            fieldbackground=self.colors["surface"],
            rowheight=32,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Treeview.Heading",
            background=self.colors["surface_light"],
            foreground=self.colors["gold"],
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )

        # Tablo satırı seçildiğinde kullanılacak renkler.
        style.map(
            "Treeview",
            background=[("selected", self.colors["gold"])],
            foreground=[("selected", self.colors["background"])]
        )

        # Açılır menülerin genel görünümünü düzenliyoruz.
        style.configure(
            "Admin.TCombobox",
            fieldbackground=self.colors["surface_light"],
            background=self.colors["surface_light"],
            foreground=self.colors["white"],
            arrowcolor=self.colors["gold"],
            padding=8
        )

        # Combobox açılır listesinin Windows varsayılan beyaz
        # görünümünü LUMIÈRE renk paletine uyarlıyoruz.
        # Bu ayarlar yönetici panelindeki tüm ttk Combobox
        # listelerinde geçerli olur.
        self.option_add(
            "*TCombobox*Listbox*Background",
            self.colors["surface"]
        )
        self.option_add(
            "*TCombobox*Listbox*Foreground",
            self.colors["white"]
        )
        self.option_add(
            "*TCombobox*Listbox*selectBackground",
            self.colors["gold"]
        )
        self.option_add(
            "*TCombobox*Listbox*selectForeground",
            self.colors["background"]
        )
        self.option_add(
            "*TCombobox*Listbox*Font",
            ("Segoe UI", 10)
        )
        self.option_add(
            "*TCombobox*Listbox*borderWidth",
            0
        )

    def clear_page(self):
        # Mevcut sayfadaki bütün bileşenleri kaldırıyoruz.
        # Böylece yeni ekran aynı pencere içerisinde açılabilir.
        for widget in self.winfo_children():
            widget.destroy()

    def go_home(self):
        """Admin panelini kapatıp ana sayfaya döner."""

        # Oturum durumunu sıfırlayıp ana sayfaya dönüyoruz.
        self.logged_in = False
        self.destroy()
        self.on_home()

    def create_button(self, parent, text, command, primary=True):
        # Butonun ana veya ikincil olmasına göre renk belirliyoruz.
        background = (
            self.colors["gold"]
            if primary else self.colors["surface_light"]
        )

        foreground = (
            self.colors["background"]
            if primary else self.colors["white"]
        )

        # Ortak tasarıma sahip buton oluşturuyoruz.
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=background,
            fg=foreground,
            activebackground=background,
            activeforeground=foreground,
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=16,
            pady=10
        )

    def create_label(self, parent, text, size=10, color=None, bold=False):
        # Aynı tasarıma sahip metin etiketleri oluşturmak için kullanılır.
        return tk.Label(
            parent,
            text=text,
            font=(
                "Segoe UI",
                size,
                "bold" if bold else "normal"
            ),
            fg=color or self.colors["white"],
            bg=self.colors["surface"]
        )

    def create_treeview(self, parent, columns, headings):
        # Verilerin tablo biçiminde gösterilmesini sağlayan bileşeni oluşturuyoruz.
        tree = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            height=12
        )

        # Tablo sütunlarının başlıklarını ve hizalamalarını ayarlıyoruz.
        for column, heading in zip(columns, headings):
            tree.heading(column, text=heading)
            tree.column(column, anchor="center", width=120)

        # Tabloya dikey kaydırma çubuğu ekliyoruz.
        scrollbar = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return tree

    # ==================================================
    # 1. YÖNETİCİ GİRİŞİ
    # ==================================================

    def show_login_page(self):
        # Önceki ekranı temizleyip yönetici giriş ekranını hazırlıyoruz.
        self.clear_page()

        login_card = tk.Frame(
            self,
            bg=self.colors["surface"],
            highlightbackground=self.colors["gold"],
            highlightthickness=1
        )

        # Giriş kartını pencerenin ortasına yerleştiriyoruz.
        login_card.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=420,
            height=480
        )

        tk.Label(
            login_card,
            text="LUMIÈRE",
            font=("Georgia", 30, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(pady=(35, 5))

        self.create_label(
            login_card,
            "ADMINISTRATION PANEL",
            9,
            self.colors["muted"],
            True
        ).pack(pady=(0, 30))

        # Kullanıcı adı giriş alanı.
        self.create_label(
            login_card,
            "KULLANICI ADI",
            9,
            self.colors["gold"],
            True
        ).pack(anchor="w", padx=45, pady=(5, 8))

        self.username_entry = tk.Entry(
            login_card,
            bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat",
            font=("Segoe UI", 11)
        )
        self.username_entry.pack(fill="x", padx=45, ipady=11)

        # Şifre giriş alanı. show="*" karakterleri gizler.
        self.create_label(
            login_card,
            "ŞİFRE",
            9,
            self.colors["gold"],
            True
        ).pack(anchor="w", padx=45, pady=(18, 8))

        self.password_entry = tk.Entry(
            login_card,
            show="*",
            bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat",
            font=("Segoe UI", 11)
        )
        self.password_entry.pack(fill="x", padx=45, ipady=11)

        # Giriş butonu, login fonksiyonunu çalıştırır.
        self.create_button(
            login_card,
            "GİRİŞ YAP  →",
            self.login
        ).pack(fill="x", padx=45, pady=25)

        # Ana sayfaya dönüş butonu.
        self.create_button(
            login_card,
            "ANA SAYFAYA DÖN",
            self.go_home,
            primary=False
        ).pack(fill="x", padx=45)

        # Kullanıcı adı alanına otomatik odaklanıyoruz.
        self.username_entry.focus_set()

        # Enter tuşuna basıldığında da giriş yapılmasını sağlıyoruz.
        self.password_entry.bind(
            "<Return>",
            lambda event: self.login()
        )

    def login(self):
        # Giriş alanlarındaki bilgileri alıp boşlukları temizliyoruz.
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        # Girilen bilgileri yönetici kullanıcı bilgileriyle karşılaştırıyoruz.
        if username == "admin" and password == "admin123":
            self.logged_in = True
            self.show_dashboard()
        else:
            # Bilgiler yanlışsa hata penceresi gösteriyoruz.
            messagebox.showerror(
                "Giriş Başarısız",
                "Kullanıcı adı veya şifre hatalı."
            )

    # ==================================================
    # 2. YÖNETİCİ ANA EKRANI
    # ==================================================

    def show_dashboard(self):
        # Yönetici giriş yaptıktan sonra ana yönetim ekranını açıyoruz.
        self.clear_page()

        header = tk.Frame(self, bg=self.colors["background"])
        header.pack(fill="x", padx=35, pady=20)

        tk.Label(
            header,
            text="LUMIÈRE",
            font=("Georgia", 24, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["background"]
        ).pack(side="left")

        self.create_button(
            header,
            "ÇIKIŞ YAP",
            self.logout,
            primary=False
        ).pack(side="right")

        tk.Label(
            self,
            text="YÖNETİM MERKEZİ",
            font=("Georgia", 25, "bold"),
            fg=self.colors["white"],
            bg=self.colors["background"]
        ).pack(pady=(15, 5))

        tk.Label(
            self,
            text="Otelinizin tüm operasyonlarını buradan yönetin.",
            font=("Segoe UI", 10),
            fg=self.colors["muted"],
            bg=self.colors["background"]
        ).pack(pady=(0, 25))

        # İstatistik kartlarını ve tarih bazlı doluluk alanını oluşturuyoruz.
        self.create_statistics()
        self.create_date_occupancy_section()

        # Yönetim sayfalarına geçiş için butonları hazırlıyoruz.
        navigation = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        navigation.pack(fill="x", padx=45, pady=18)

        for index in range(3):
            navigation.columnconfigure(index, weight=1)

        self.create_button(
            navigation,
            "ODA YÖNETİMİ",
            self.show_rooms
        ).grid(row=0, column=0, sticky="ew", padx=8, pady=8)

        self.create_button(
            navigation,
            "REZERVASYONLAR",
            self.show_reservations
        ).grid(row=0, column=1, sticky="ew", padx=8, pady=8)

        self.create_button(
            navigation,
            "MÜŞTERİLER",
            self.show_customers
        ).grid(row=0, column=2, sticky="ew", padx=8, pady=8)

        self.create_button(
            navigation,
            "RAPORLAMA VE İSTATİSTİKLER",
            self.show_reports
        ).grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=8,
            pady=8
        )

        self.create_button(
            navigation,
            "ANA SAYFAYA DÖN",
            self.go_home,
            primary=False
        ).grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=8,
            pady=8
        )

    def create_statistics(self):
        # Oteldeki oda, rezervasyon ve müşteri kayıtlarını alıyoruz.
        rooms = self.hotel.get_rooms()
        reservations = self.hotel.get_reservations()
        customers = self.hotel.get_customers()

        # Yalnızca aktif durumdaki rezervasyonları filtreliyoruz.
        active_reservations = [
            reservation for reservation in reservations
            if reservation.status == "active"
        ]

        # İptal edilen rezervasyonları aktif rezervasyonlardan ayrı raporla.
        cancelled_reservations = [
            reservation for reservation in reservations
            if reservation.status == "cancelled"
        ]

        # Aktif rezervasyonların toplam ücretlerini toplayarak geliri hesaplıyoruz.
        total_revenue = sum(
            reservation.total_price
            for reservation in active_reservations
        )

        # Bugünün tarihine göre hangi odaların dolu olduğunu buluyoruz.
        today = date.today()

        occupied_rooms = {
            reservation.room_number
            for reservation in active_reservations
            if reservation.check_in <= today < reservation.check_out
        }

        # Dolu oda sayısının toplam oda sayısına oranından doluluk yüzdesini buluyoruz.
        occupancy = (
            len(occupied_rooms) / len(rooms) * 100
            if rooms else 0
        )

        # Hesaplanan bilgileri istatistik kartlarında göstermek için hazırlıyoruz.
        statistics = [
            ("TOPLAM ODA", len(rooms)),
            ("AKTİF REZERVASYON", len(active_reservations)),
            ("TOPLAM MÜŞTERİ", len(customers)),
            ("TOPLAM GELİR", f"{total_revenue:,.2f} TL"),
            ("BUGÜNKÜ DOLULUK", f"%{occupancy:.1f}"),
            ("İPTAL EDİLEN REZERVASYON", len(cancelled_reservations))
        ]

        stats_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        stats_frame.pack(fill="x", padx=35)

        # Her istatistik için ayrı bir görsel kart oluşturuyoruz.
        for index, (title, value) in enumerate(statistics):
            card = tk.Frame(
                stats_frame,
                bg=self.colors["surface"],
                highlightbackground="#34445A",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5,
                pady=5
            )

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 8, "bold"),
                fg=self.colors["muted"],
                bg=self.colors["surface"]
            ).pack(padx=12, pady=(18, 8))

            tk.Label(
                card,
                text=str(value),
                font=("Georgia", 15, "bold"),
                fg=self.colors["gold"],
                bg=self.colors["surface"]
            ).pack(padx=12, pady=(0, 18))

            stats_frame.columnconfigure(index, weight=1)


    def create_date_occupancy_section(self):
        """Seçilen tarihe ait oda doluluğunu gösteren kompakt alan."""

        # Başlangıçta bugünün tarihini seçili olarak belirliyoruz.
        self.occupancy_date = date.today()

        section = tk.Frame(
            self,
            bg=self.colors["surface"],
            highlightbackground="#34445A",
            highlightthickness=1
        )
        section.pack(fill="x", padx=40, pady=(14, 0))

        left = tk.Frame(section, bg=self.colors["surface"])
        left.pack(side="left", fill="y", padx=20, pady=13)

        tk.Label(
            left,
            text="SEÇİLEN TARİHTE DOLULUK",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(anchor="w")

        self.occupancy_date_label = tk.Label(
            left,
            text=self.occupancy_date.strftime("%d.%m.%Y"),
            font=("Segoe UI", 10),
            fg=self.colors["white"],
            bg=self.colors["surface"]
        )
        self.occupancy_date_label.pack(anchor="w", pady=(4, 0))

        # Takvim butonuna basıldığında tarih seçme penceresini açıyoruz.
        self.create_button(
            section,
            "TAKVİMDEN TARİH SEÇ",
            self.open_occupancy_date_picker,
            primary=False
        ).pack(side="left", padx=(8, 18), pady=13)

        result = tk.Frame(section, bg=self.colors["surface"])
        result.pack(side="right", padx=22, pady=10)

        self.occupancy_percent_label = tk.Label(
            result,
            text="%0,0",
            font=("Georgia", 19, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        )
        self.occupancy_percent_label.pack(anchor="e")

        self.occupancy_rooms_label = tk.Label(
            result,
            text="0 dolu  •  0 müsait oda",
            font=("Segoe UI", 8),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        )
        self.occupancy_rooms_label.pack(anchor="e", pady=(2, 0))

        # İlk açılışta bugünün doluluk bilgisini hesaplıyoruz.
        self.update_date_occupancy()

    def open_occupancy_date_picker(self):
        """Geçmiş veya gelecek herhangi bir gün için doluluk seçimi."""

        # Yöneticiye istediği tarihi takvimden seçme imkânı veriyoruz.
        AdminDatePicker(
            self,
            self.colors,
            self.occupancy_date,
            date.min,
            self.select_occupancy_date
        )

    def select_occupancy_date(self, selected_date):
        # Takvimden seçilen tarihi kaydedip ekrandaki tarihi güncelliyoruz.
        self.occupancy_date = selected_date
        self.occupancy_date_label.config(
            text=selected_date.strftime("%d.%m.%Y")
        )

        # Yeni tarih için oda doluluğunu yeniden hesaplıyoruz.
        self.update_date_occupancy()

    def update_date_occupancy(self):
        """Seçilen gün içinde konaklaması süren aktif rezervasyonları sayar."""

        rooms = self.hotel.get_rooms()
        reservations = self.hotel.get_reservations()

        # Mevcut oda numaralarını bir küme içerisinde tutuyoruz.
        room_numbers = {int(room.room_number) for room in rooms}

        # Seçilen tarihte konaklaması devam eden aktif rezervasyonların odalarını buluyoruz.
        occupied_rooms = {
            int(reservation.room_number)
            for reservation in reservations
            if reservation.status == "active"
            and reservation.check_in <= self.occupancy_date < reservation.check_out
            and int(reservation.room_number) in room_numbers
        }

        # Dolu ve müsait oda sayılarını hesaplıyoruz.
        occupied_count = len(occupied_rooms)
        available_count = max(0, len(room_numbers) - occupied_count)

        # Toplam oda sayısına göre doluluk yüzdesini hesaplıyoruz.
        occupancy = (
            occupied_count / len(room_numbers) * 100
            if room_numbers else 0
        )

        # Hesaplanan sonuçları arayüzdeki etiketlere yazdırıyoruz.
        self.occupancy_percent_label.config(
            text=f"%{occupancy:.1f}".replace(".", ",")
        )
        self.occupancy_rooms_label.config(
            text=f"{occupied_count} dolu  •  {available_count} müsait oda"
        )

    
    # ==================================================
    # RAPORLAMA VE İSTATİSTİKLER
    # ==================================================

    def show_reports(self):
        """Gelir, rezervasyon ve oda türü raporlarını gösterir."""

        # Raporlama ekranını açıp mevcut verileri alıyoruz.
        self.clear_page()
        self.create_page_header("RAPORLAMA VE İSTATİSTİKLER")

        reservations = self.hotel.get_reservations()

        # Raporlarda aktif ve iptal edilmiş rezervasyonları ayrı değerlendiriyoruz.
        active_reservations = [
            reservation for reservation in reservations
            if reservation.status == "active"
        ]

        cancelled_reservations = [
            reservation for reservation in reservations
            if reservation.status == "cancelled"
        ]

        # Aktif rezervasyonlardan elde edilen toplam geliri hesaplıyoruz.
        total_revenue = sum(
            reservation.total_price
            for reservation in active_reservations
        )

        # Genel istatistik kartları
        summary_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        summary_frame.pack(fill="x", padx=30, pady=(5, 15))

        statistics = [
            ("TOPLAM REZERVASYON", len(reservations)),
            ("AKTİF REZERVASYON", len(active_reservations)),
            ("İPTAL EDİLEN", len(cancelled_reservations)),
            ("TOPLAM GELİR", f"{total_revenue:,.2f} TL")
        ]

        # Özet bilgileri ayrı kartlar halinde gösteriyoruz.
        for index, (title, value) in enumerate(statistics):
            card = tk.Frame(
                summary_frame,
                bg=self.colors["surface"],
                highlightbackground="#34445A",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5,
                pady=5
            )

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 8, "bold"),
                fg=self.colors["muted"],
                bg=self.colors["surface"]
            ).pack(padx=8, pady=(15, 7))

            tk.Label(
                card,
                text=str(value),
                font=("Georgia", 13, "bold"),
                fg=self.colors["gold"],
                bg=self.colors["surface"]
            ).pack(padx=8, pady=(0, 15))

            summary_frame.columnconfigure(index, weight=1)

        # Aylık gelir ve oda türü raporlarını yan yana yerleştiriyoruz.
        tables_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        tables_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=5
        )

        tables_frame.columnconfigure(0, weight=1)
        tables_frame.columnconfigure(1, weight=1)
        tables_frame.rowconfigure(0, weight=1)

        # Aylık gelir tablosu
        monthly_frame = tk.Frame(
            tables_frame,
            bg=self.colors["surface"],
            highlightbackground="#34445A",
            highlightthickness=1
        )
        monthly_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 7),
            pady=5
        )

        tk.Label(
            monthly_frame,
            text="AYLIK GELİR RAPORU",
            font=("Segoe UI", 11, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(pady=12)

        monthly_table_frame = tk.Frame(
            monthly_frame,
            bg=self.colors["surface"]
        )
        monthly_table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.monthly_report_tree = self.create_treeview(
            monthly_table_frame,
            ("month", "reservation_count", "revenue"),
            ("AY", "REZERVASYON", "GELİR")
        )

        self.monthly_report_tree.column("month", width=115)
        self.monthly_report_tree.column("reservation_count", width=95)
        self.monthly_report_tree.column("revenue", width=130)

        # Oda türü tablosu
        room_type_frame = tk.Frame(
            tables_frame,
            bg=self.colors["surface"],
            highlightbackground="#34445A",
            highlightthickness=1
        )
        room_type_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(7, 0),
            pady=5
        )

        tk.Label(
            room_type_frame,
            text="ODA TÜRÜNE GÖRE PERFORMANS",
            font=("Segoe UI", 11, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(pady=12)

        room_type_table_frame = tk.Frame(
            room_type_frame,
            bg=self.colors["surface"]
        )
        room_type_table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.room_type_report_tree = self.create_treeview(
            room_type_table_frame,
            ("room_type", "reservation_count", "revenue"),
            ("ODA TÜRÜ", "REZERVASYON", "GELİR")
        )

        self.room_type_report_tree.column("room_type", width=110)
        self.room_type_report_tree.column("reservation_count", width=95)
        self.room_type_report_tree.column("revenue", width=130)

        # Hesaplanan verileri ilgili tablolara aktarıyoruz.
        self.fill_monthly_report(active_reservations)
        self.fill_room_type_report(active_reservations)

        self.create_button(
            self,
            "← YÖNETİM MERKEZİ",
            self.show_dashboard,
            primary=False
        ).pack(pady=12)

    def fill_monthly_report(self, active_reservations):
        """
        Aktif rezervasyon gelirlerini konaklanan gecelere göre
        ilgili aylara dağıtır.
        """

        # Önce tabloda daha önce gösterilen satırları temizliyoruz.
        self.monthly_report_tree.delete(
            *self.monthly_report_tree.get_children()
        )

        # Aylık gelirleri ve rezervasyon sayılarını saklayacağımız sözlük.
        monthly_data = {}

        month_names = [
            "Ocak", "Şubat", "Mart", "Nisan",
            "Mayıs", "Haziran", "Temmuz", "Ağustos",
            "Eylül", "Ekim", "Kasım", "Aralık"
        ]

        # Her aktif rezervasyonun konaklama günlerini tek tek inceliyoruz.
        for reservation in active_reservations:
            current_day = reservation.check_in

            # Çıkış günü konaklama gecesi olmadığı için dahil edilmez.
            while current_day < reservation.check_out:
                # Yıl ve ay bilgisi, geliri doğru aya yerleştirmek için kullanılır.
                month_key = (
                    current_day.year,
                    current_day.month
                )

                # Ay daha önce oluşturulmadıysa başlangıç verilerini hazırlıyoruz.
                if month_key not in monthly_data:
                    monthly_data[month_key] = {
                        "revenue": 0,
                        "reservations": set()
                    }

                # İlgili geceye ait oda ücretini o ayın gelirine ekliyoruz.
                monthly_data[month_key]["revenue"] += (
                    reservation.price_per_night
                )

                # Aynı rezervasyonu aynı ayda birden fazla kez saymamak için set kullanıyoruz.
                monthly_data[month_key]["reservations"].add(
                    reservation.reservation_id
                )

                # Bir sonraki konaklama gününe geçiyoruz.
                current_day += timedelta(days=1)

        # Aylara göre sıralanmış verileri tabloya ekliyoruz.
        for year, month in sorted(monthly_data):
            data = monthly_data[(year, month)]

            month_text = (
                f"{month_names[month - 1]} {year}"
            )

            self.monthly_report_tree.insert(
                "",
                "end",
                values=(
                    month_text,
                    len(data["reservations"]),
                    f"{data['revenue']:,.2f} TL"
                )
            )

        # Hiç rezervasyon yoksa tabloya bilgilendirme satırı ekliyoruz.
        if not monthly_data:
            self.monthly_report_tree.insert(
                "",
                "end",
                values=("Henüz veri yok", "-", "-")
            )

    def fill_room_type_report(self, active_reservations):
        """Oda türlerine göre aktif rezervasyon ve gelir dağılımını hesaplar."""

        # Önce eski rapor satırlarını temizliyoruz.
        self.room_type_report_tree.delete(
            *self.room_type_report_tree.get_children()
        )

        room_types = {}

        # Oteldeki mevcut oda türlerini başlangıçta oluştur.
        for room in self.hotel.get_rooms():
            if room.room_type not in room_types:
                room_types[room.room_type] = {
                    "reservation_count": 0,
                    "revenue": 0
                }

        # Aktif rezervasyonları oda türlerine göre grupluyoruz.
        for reservation in active_reservations:
            room = self.hotel.get_room(
                reservation.room_number
            )

            # Oda bulunamazsa türünü Bilinmeyen olarak kabul ediyoruz.
            room_type = (
                room.room_type if room is not None
                else "Bilinmeyen"
            )

            if room_type not in room_types:
                room_types[room_type] = {
                    "reservation_count": 0,
                    "revenue": 0
                }

            # İlgili oda türünün rezervasyon sayısını ve gelirini artırıyoruz.
            room_types[room_type]["reservation_count"] += 1
            room_types[room_type]["revenue"] += (
                reservation.total_price
            )

        # Hesaplanan oda türü verilerini tabloya aktarıyoruz.
        for room_type, data in room_types.items():
            self.room_type_report_tree.insert(
                "",
                "end",
                values=(
                    room_type,
                    data["reservation_count"],
                    f"{data['revenue']:,.2f} TL"
                )
            )

        if not room_types:
            self.room_type_report_tree.insert(
                "",
                "end",
                values=("Henüz veri yok", "-", "-")
            )


    def logout(self):
        # Yönetici oturumunu kapatıp tekrar giriş ekranına dönüyoruz.
        self.logged_in = False
        self.show_login_page()

    # ==================================================
    # 3. ODA YÖNETİMİ
    # ==================================================

    def show_rooms(self):
        # Oda yönetimi ekranını oluşturuyoruz.
        self.clear_page()
        self.create_page_header("ODA YÖNETİMİ")

        toolbar = tk.Frame(self, bg=self.colors["background"])
        toolbar.pack(fill="x", padx=35, pady=12)

        # Oda ekleme, düzenleme ve silme işlemlerinin butonları.
        self.create_button(
            toolbar,
            "+ YENİ ODA EKLE",
            self.add_room_window
        ).pack(side="left")

        self.create_button(
            toolbar,
            "SEÇİLİ ODAYI DÜZENLE",
            self.edit_room_window,
            primary=False
        ).pack(side="left", padx=8)

        self.create_button(
            toolbar,
            "SEÇİLİ ODAYI SİL",
            self.delete_room,
            primary=False
        ).pack(side="left")

        table_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=10
        )

        # Odaları numara, tür, kapasite ve fiyat bilgileriyle listeliyoruz.
        self.room_tree = self.create_treeview(
            table_frame,
            ("number", "type", "capacity", "price"),
            ("ODA NUMARASI", "ODA TİPİ", "KAPASİTE", "GECELİK ÜCRET")
        )

        self.refresh_rooms()

        self.create_button(
            self,
            "← YÖNETİM MERKEZİ",
            self.show_dashboard,
            primary=False
        ).pack(pady=15)

    def create_page_header(self, title):
        # Yönetim alt sayfalarında ortak başlık alanını oluşturuyoruz.
        header = tk.Frame(self, bg=self.colors["background"])
        header.pack(fill="x", padx=35, pady=20)

        tk.Label(
            header,
            text="LUMIÈRE",
            font=("Georgia", 22, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["background"]
        ).pack(side="left")

        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 13, "bold"),
            fg=self.colors["white"],
            bg=self.colors["background"]
        ).pack(side="right")

    def refresh_rooms(self):
        # Önce odalar tablosundaki eski satırları siliyoruz.
        self.room_tree.delete(*self.room_tree.get_children())

        # Güncel oda listesini tablodaki satırlara aktarıyoruz.
        for room in self.hotel.get_rooms():
            self.room_tree.insert(
                "",
                "end",
                values=(
                    room.room_number,
                    room.room_type,
                    room.capacity,
                    f"{room.price_per_night:,.2f} TL"
                )
            )

    def get_selected_room(self):
        # Tabloda yönetici tarafından seçilen satırı alıyoruz.
        selection = self.room_tree.selection()

        if not selection:
            messagebox.showwarning(
                "Oda Seçilmedi",
                "Lütfen işlem yapmak için bir oda seçin."
            )
            return None

        # Seçilen satırdaki oda numarasından oda nesnesini buluyoruz.
        room_number = int(
            self.room_tree.item(selection[0], "values")[0]
        )

        return self.hotel.get_room(room_number)

    def add_room_window(self):
        # Yeni oda eklemek için ortak oda formunu açıyoruz.
        self.room_form_window("YENİ ODA EKLE")

    def edit_room_window(self):
        # Önce düzenlenecek odayı seçiyoruz.
        room = self.get_selected_room()

        if room is None:
            return

        # Seçilen odanın bilgilerini forma aktarıyoruz.
        self.room_form_window("ODA DÜZENLE", room)

    def room_form_window(self, title, room=None):
        """Yeni oda ekleme ve mevcut odayı düzenleme formu."""

        # Oda ekleme veya düzenleme için ayrı bir pencere açıyoruz.
        window = tk.Toplevel(self)
        window.title(title)
        window.geometry("420x480")
        window.resizable(False, False)
        window.configure(bg=self.colors["surface"])
        window.transient(self)
        window.grab_set()

        tk.Label(
            window,
            text=title,
            font=("Georgia", 18, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(pady=25)

        # Oda numarası giriş alanı.
        tk.Label(
            window,
            text="ODA NUMARASI",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        ).pack(anchor="w", padx=40, pady=(8, 5))

        room_number_entry = tk.Entry(
            window,
            bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat",
            font=("Segoe UI", 10)
        )
        room_number_entry.pack(fill="x", padx=40, ipady=9)

        # Düzenleme yapılıyorsa mevcut oda numarasını alana yazıyoruz.
        if room is not None:
            room_number_entry.insert(0, str(room.room_number))

        # Oda tipi açılır menüsü
        tk.Label(
            window,
            text="ODA TİPİ",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        ).pack(anchor="w", padx=40, pady=(18, 5))

        room_type_var = tk.StringVar()

        room_type_combo = ttk.Combobox(
            window,
            textvariable=room_type_var,
            values=list(self.room_types.keys()),
            state="readonly",
            style="Admin.TCombobox",
            font=("Segoe UI", 10)
        )
        room_type_combo.pack(fill="x", padx=40, ipady=6)

        # Oda tipine göre otomatik belirlenen kapasite alanı.
        tk.Label(
            window,
            text="ODA KAPASİTESİ",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        ).pack(anchor="w", padx=40, pady=(18, 5))

        capacity_var = tk.StringVar()

        capacity_entry = ttk.Entry(
            window,
            textvariable=capacity_var,
            state="readonly",
            font=("Segoe UI", 10)
        )
        capacity_entry.pack(fill="x", padx=40, ipady=6)

        # Oda tipine göre otomatik belirlenen fiyat alanı.
        tk.Label(
            window,
            text="GECELİK ÜCRET",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        ).pack(anchor="w", padx=40, pady=(18, 5))

        price_var = tk.StringVar()

        price_entry = ttk.Entry(
            window,
            textvariable=price_var,
            state="readonly",
            font=("Segoe UI", 10)
        )
        price_entry.pack(fill="x", padx=40, ipady=6)

        # Seçilen oda tipine göre kapasite ve fiyat alanlarını güncelliyoruz.
        def update_room_details(event=None):
            selected_type = room_type_var.get()

            if selected_type in self.room_types:
                details = self.room_types[selected_type]

                capacity_var.set(
                    f"{details['capacity']} kişi"
                )

                price_var.set(
                    f"{details['price']:,.2f} TL"
                )

        # Açılır menüde seçim değiştiğinde bilgileri yeniliyoruz.
        room_type_combo.bind(
            "<<ComboboxSelected>>",
            update_room_details
        )

        # Düzenleme ekranında mevcut oda tipini seç
        if room is not None and room.room_type in self.room_types:
            room_type_combo.set(room.room_type)
        else:
            room_type_combo.current(0)

        update_room_details()

        # Kaydetme işlemi
        def save_room():
            try:
                # Formdan gelen oda numarasını sayıya dönüştürüyoruz.
                room_number = int(
                    room_number_entry.get().strip()
                )

                selected_type = room_type_var.get()

                if room_number <= 0:
                    raise ValueError(
                        "Oda numarası pozitif olmalıdır."
                    )

                if selected_type not in self.room_types:
                    raise ValueError(
                        "Lütfen geçerli bir oda tipi seçin."
                    )

                # Seçilen oda tipinin kapasite ve fiyat bilgilerini alıyoruz.
                details = self.room_types[selected_type]

                existing = self.hotel.get_room(room_number)

                # Yeni oda eklenirken aynı numaranın kullanılmasını engelliyoruz.
                if room is None and existing is not None:
                    raise ValueError(
                        "Bu oda numarası zaten kullanılıyor."
                    )

                # Oda numarası değiştiriliyorsa yeni numaranın boşta olduğunu kontrol ediyoruz.
                if room is not None and room_number != room.room_number:
                    if existing is not None:
                        raise ValueError(
                            "Yeni oda numarası başka bir odaya ait."
                        )

                    # Aktif rezervasyonu olan odanın numarasının değiştirilmesini engelliyoruz.
                    if any(
                        reservation.room_number == room.room_number
                        and reservation.status == "active"
                        for reservation in self.hotel.get_reservations()
                    ):
                        raise ValueError(
                            "Aktif rezervasyonu olan odanın numarası değiştirilemez."
                        )

                # Mevcut aktif rezervasyonların kapasitesini kontrol et
                if room is not None:
                    if any(
                        reservation.room_number == room.room_number
                        and reservation.status == "active"
                        and reservation.guest_count > details["capacity"]
                        for reservation in self.hotel.get_reservations()
                    ):
                        raise ValueError(
                            "Seçilen oda kapasitesi mevcut aktif "
                            "rezervasyonlar için yetersiz."
                        )

                # Form bilgileriyle yeni oda nesnesi hazırlıyoruz.
                new_room = Room(
                    room_number=room_number,
                    room_type=selected_type,
                    capacity=details["capacity"],
                    price_per_night=details["price"]
                )

                # Yeni oda ekleniyorsa Hotel sınıfının ekleme metodunu kullanıyoruz.
                if room is None:
                    self.hotel.add_room(
                        room_number,
                        selected_type,
                        details["capacity"],
                        details["price"]
                    )
                else:
                    # Düzenleme yapılıyorsa eski oda nesnesini yenisiyle değiştiriyoruz.
                    self.hotel.rooms.remove(room)
                    self.hotel.rooms.append(new_room)
                    self.hotel.save_all()

                # İşlem tamamlandığında pencereyi kapatıp tabloyu yeniliyoruz.
                window.destroy()
                self.refresh_rooms()

                messagebox.showinfo(
                    "İşlem Başarılı",
                    "Oda bilgileri başarıyla kaydedildi."
                )

            except (ValueError, TypeError) as error:
                # Geçersiz bilgiler girilirse hata mesajı gösteriyoruz.
                messagebox.showerror(
                    "Hatalı Bilgi",
                    str(error)
                )

        self.create_button(
            window,
            "KAYDET",
            save_room
        ).pack(fill="x", padx=40, pady=25)

    def delete_room(self):
        # Silinecek odayı tablodan alıyoruz.
        room = self.get_selected_room()

        if room is None:
            return

        # Odaya ait aktif rezervasyon bulunup bulunmadığını kontrol ediyoruz.
        active_reservations = [
            reservation
            for reservation in self.hotel.get_reservations()
            if reservation.room_number == room.room_number
            and reservation.status == "active"
        ]

        # Aktif rezervasyon varsa oda silinemez.
        if active_reservations:
            messagebox.showerror(
                "Oda Silinemedi",
                "Bu odaya ait aktif rezervasyon bulunduğu için oda silinemez."
            )
            return

        # Silme işlemi öncesinde kullanıcıdan onay alıyoruz.
        answer = messagebox.askyesno(
            "Oda Silme",
            f"{room.room_number} numaralı oda silinsin mi?"
        )

        if not answer:
            return

        # Odayı sistemden kaldırıp değişiklikleri kaydediyoruz.
        self.hotel.rooms.remove(room)
        self.hotel.save_all()
        self.refresh_rooms()

        messagebox.showinfo(
            "İşlem Başarılı",
            "Oda başarıyla silindi."
        )

    # ==================================================
    # 4. REZERVASYON YÖNETİMİ
    # ==================================================

    def show_reservations(self):
        # Rezervasyon yönetimi ekranını açıyoruz.
        self.clear_page()
        self.create_page_header("REZERVASYON YÖNETİMİ")

        search_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        search_frame.pack(fill="x", padx=35, pady=12)

        # Rezervasyon numarasına göre arama yapılacak giriş alanı.
        self.reservation_search = tk.Entry(
            search_frame,
            bg=self.colors["surface_light"],
            fg=self.colors["white"],
            insertbackground=self.colors["white"],
            relief="flat",
            font=("Segoe UI", 10)
        )
        self.reservation_search.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10
        )

        self.reservation_search.insert(
            0,
            "Rezervasyon numarası ara..."
        )

        # Arama ve bütün rezervasyonları listeleme butonları.
        self.create_button(
            search_frame,
            "ARA",
            self.search_reservations
        ).pack(side="left", padx=8)

        self.create_button(
            search_frame,
            "TÜMÜNÜ GÖSTER",
            self.refresh_reservations,
            primary=False
        ).pack(side="left")

        table_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=10
        )

        # Rezervasyonların temel bilgilerini tablo halinde gösteriyoruz.
        self.reservation_tree = self.create_treeview(
            table_frame,
            (
                "id", "room", "customer", "checkin",
                "checkout", "guests", "total", "status"
            ),
            (
                "REZERVASYON NO", "ODA", "MÜŞTERİ",
                "GİRİŞ", "ÇIKIŞ", "MİSAFİR",
                "TOPLAM", "DURUM"
            )
        )

        self.refresh_reservations()

        # Seçilen rezervasyonu güncelleme butonu.
        self.create_button(
            self,
            "SEÇİLİ REZERVASYONU GÜNCELLE",
            self.edit_admin_reservation
        ).pack(pady=(8, 4))

        # Seçilen rezervasyonu iptal etme butonu.
        self.create_button(
            self,
            "SEÇİLİ REZERVASYONU İPTAL ET",
            self.cancel_admin_reservation,
            primary=False
        ).pack(pady=4)

        

        self.create_button(
            self,
            "← YÖNETİM MERKEZİ",
            self.show_dashboard,
            primary=False
        ).pack(pady=(0, 15))

    def refresh_reservations(self):
        # Tabloyu temizleyerek güncel rezervasyonları yeniden yüklüyoruz.
        self.reservation_tree.delete(
            *self.reservation_tree.get_children()
        )

        customers = self.hotel.get_customers()

        # Her rezervasyonun müşteri bilgilerini de bulup tabloya ekliyoruz.
        for reservation in self.hotel.get_reservations():
            customer = next(
                (
                    item for item in customers
                    if item.customer_id == reservation.customer_id
                ),
                None
            )

            # Müşteri kaydı bulunamazsa Bilinmiyor gösteriyoruz.
            customer_name = (
                customer.full_name if customer else "Bilinmiyor"
            )

            # Rezervasyon durumunu kullanıcıya Türkçe gösteriyoruz.
            status = (
                "AKTİF" if reservation.status == "active"
                else "İPTAL"
            )

            self.reservation_tree.insert(
                "",
                "end",
                values=(
                    reservation.reservation_id,
                    reservation.room_number,
                    customer_name,
                    reservation.check_in.strftime("%d.%m.%Y"),
                    reservation.check_out.strftime("%d.%m.%Y"),
                    reservation.guest_count,
                    f"{reservation.total_price:,.2f} TL",
                    status
                )
            )

    def edit_admin_reservation(self):
        """Seçili aktif rezervasyonun oda, tarih ve kişi bilgilerini düzenler."""

        # Tabloda seçili rezervasyon olup olmadığını kontrol ediyoruz.
        selection = self.reservation_tree.selection()

        if not selection:
            messagebox.showwarning(
                "Rezervasyon Seçilmedi",
                "Lütfen güncellemek istediğiniz rezervasyonu seçin."
            )
            return

        # Seçilen satırdan rezervasyon numarasını alıyoruz.
        reservation_id = self.reservation_tree.item(
            selection[0], "values"
        )[0]

        # Rezervasyon numarasıyla sistemdeki kaydı buluyoruz.
        reservation = self.hotel.get_reservation(reservation_id)

        if reservation is None:
            messagebox.showerror(
                "Rezervasyon Bulunamadı",
                "Seçilen rezervasyon artık mevcut değil."
            )
            self.refresh_reservations()
            return

        # İptal edilmiş rezervasyonların düzenlenmesini engelliyoruz.
        if reservation.status != "active":
            messagebox.showwarning(
                "Güncelleme Yapılamaz",
                "İptal edilmiş rezervasyonlar güncellenemez."
            )
            return

        # Rezervasyon güncelleme penceresini oluşturuyoruz.
        window = tk.Toplevel(self)
        window.title("REZERVASYON GÜNCELLE")
        window.geometry("460x560")
        window.resizable(False, False)
        window.configure(bg=self.colors["surface"])
        window.transient(self)

        # Pencereyi ekranın ortasına yerleştiriyoruz.
        window.update_idletasks()
        self.update_idletasks()
        x = (window.winfo_screenwidth() - 460) // 2
        y = (window.winfo_screenheight() - 560) // 2
        window.geometry(f"+{max(0, x)}+{max(0, y)}")
        window.grab_set()

        tk.Label(
            window,
            text="REZERVASYONU DÜZENLE",
            font=("Georgia", 18, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(pady=(25, 8))

        tk.Label(
            window,
            text=reservation.reservation_id,
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        ).pack(pady=(0, 18))

        form = tk.Frame(window, bg=self.colors["surface"])
        form.pack(fill="both", expand=True, padx=40)

        # Form alanlarının başlıklarını ortak biçimde oluşturuyoruz.
        def add_field_label(text):
            tk.Label(
                form,
                text=text,
                font=("Segoe UI", 9, "bold"),
                fg=self.colors["gold"],
                bg=self.colors["surface"]
            ).pack(anchor="w", pady=(10, 5))

        # Mevcut giriş ve çıkış tarihlerini metin değişkenlerine aktarıyoruz.
        check_in_var = tk.StringVar(
            value=reservation.check_in.strftime("%d.%m.%Y")
        )
        check_out_var = tk.StringVar(
            value=reservation.check_out.strftime("%d.%m.%Y")
        )

        # Tarih giriş alanını ve takvim açma butonunu oluşturan yardımcı fonksiyon.
        def add_date_picker(label_text, date_var, minimum_date, minimum_getter=None):
            add_field_label(label_text)
            date_row = tk.Frame(form, bg=self.colors["surface"])
            date_row.pack(fill="x")

            date_display = tk.Entry(
                date_row, textvariable=date_var, state="readonly",
                readonlybackground=self.colors["surface_light"],
                fg=self.colors["white"], relief="flat", font=("Segoe UI", 10)
            )
            date_display.pack(side="left", fill="x", expand=True, ipady=8)

            # Takvim penceresini açarak kullanıcının tarih seçmesini sağlıyoruz.
            def open_picker():
                try:
                    current = datetime.strptime(date_var.get(), "%d.%m.%Y").date()
                except ValueError:
                    current = minimum_getter() if minimum_getter else minimum_date

                min_value = minimum_getter() if minimum_getter else minimum_date

                # Takvimden seçilen tarihi ilgili alana yazıyoruz.
                def set_date(chosen_date):
                    date_var.set(chosen_date.strftime("%d.%m.%Y"))

                    if date_var is check_in_var:
                        # Giriş tarihi değişince çıkış tarihi en az bir gün sonrası olur.
                        try:
                            current_out = datetime.strptime(
                                check_out_var.get(), "%d.%m.%Y"
                            ).date()
                        except ValueError:
                            current_out = chosen_date

                        if current_out <= chosen_date:
                            check_out_var.set(
                                (chosen_date + timedelta(days=1)).strftime("%d.%m.%Y")
                            )

                AdminDatePicker(
                    window, self.colors, current, min_value, set_date
                )

            tk.Button(
                date_row, text="▦", command=open_picker,
                bg=self.colors["gold"], fg=self.colors["background"],
                activebackground=self.colors["gold"], relief="flat",
                cursor="hand2", font=("Segoe UI", 12, "bold"), padx=14
            ).pack(side="left", padx=(8, 0), ipady=2)

        # Giriş tarihi seçimi.
        add_date_picker("GİRİŞ TARİHİ", check_in_var, date.today())

        # Çıkış tarihi için giriş tarihinden en az bir gün sonrasını belirliyoruz.
        def checkout_minimum():
            try:
                return datetime.strptime(check_in_var.get(), "%d.%m.%Y").date() + timedelta(days=1)
            except ValueError:
                return date.today() + timedelta(days=1)

        # Çıkış tarihi seçimi.
        add_date_picker(
            "ÇIKIŞ TARİHİ", check_out_var,
            date.today() + timedelta(days=1),
            minimum_getter=checkout_minimum
        )

        # Rezervasyonun taşınabileceği oda numaralarını listeliyoruz.
        add_field_label("ODA")
        room_numbers = sorted(
            room.room_number for room in self.hotel.get_rooms()
        )
        room_var = tk.StringVar(value=str(reservation.room_number))

        room_combo = ttk.Combobox(
            form,
            textvariable=room_var,
            values=[str(number) for number in room_numbers],
            state="readonly",
            style="Admin.TCombobox",
            font=("Segoe UI", 10)
        )
        room_combo.pack(fill="x", ipady=6)

        # Misafir sayısını belirlemek için sayısal alan.
        add_field_label("MİSAFİR SAYISI")
        guest_var = tk.StringVar(value=str(reservation.guest_count))

        guest_spinbox = ttk.Spinbox(
            form,
            from_=1,
            to=max(
                (room.capacity for room in self.hotel.get_rooms()),
                default=1
            ),
            textvariable=guest_var,
            font=("Segoe UI", 10)
        )
        guest_spinbox.pack(fill="x", ipady=6)

        # Oda değiştirildiğinde misafir sayısının üst sınırını güncelliyoruz.
        def update_guest_limit(event=None):
            try:
                selected_room = self.hotel.get_room(int(room_var.get()))
                if selected_room is not None:
                    guest_spinbox.configure(to=selected_room.capacity)
            except (ValueError, tk.TclError):
                return

        room_combo.bind("<<ComboboxSelected>>", update_guest_limit)
        update_guest_limit()

        tk.Label(
            form,
            text="Not: Oda değiştiğinde yeni odanın güncel gecelik ücreti uygulanır.",
            font=("Segoe UI", 8),
            fg=self.colors["muted"],
            bg=self.colors["surface"],
            wraplength=370,
            justify="left"
        ).pack(anchor="w", pady=(14, 0))

        # Güncellenen form bilgilerini kaydetme işlemi.
        def save_changes():
            try:
                # Tarih metinlerini Python date nesnesine dönüştürüyoruz.
                check_in = datetime.strptime(
                    check_in_var.get().strip(), "%d.%m.%Y"
                ).date()
                check_out = datetime.strptime(
                    check_out_var.get().strip(), "%d.%m.%Y"
                ).date()

                # Asıl güncelleme işlemini Hotel sınıfına iletiyoruz.
                # Tarih çakışması ve oda kapasitesi kontrolleri orada yapılır.
                self.hotel.update_reservation(
                    reservation_id=reservation_id,
                    room_number=int(room_var.get()),
                    check_in=check_in,
                    check_out=check_out,
                    guest_count=int(guest_var.get())
                )

                # Başarılı işlemden sonra pencereyi kapatıp tabloyu yeniliyoruz.
                window.destroy()
                self.refresh_reservations()

                messagebox.showinfo(
                    "İşlem Başarılı",
                    "Rezervasyon bilgileri başarıyla güncellendi."
                )

            except (ValueError, TypeError) as error:
                # Hatalı tarih veya sayısal bilgi girilirse kullanıcıyı bilgilendiriyoruz.
                messagebox.showerror(
                    "Güncelleme Yapılamadı",
                    str(error)
                )

        self.create_button(
            window,
            "DEĞİŞİKLİKLERİ KAYDET",
            save_changes
        ).pack(fill="x", padx=40, pady=24)

    def search_reservations(self):
        # Arama alanındaki metni alıp büyük harfe dönüştürüyoruz.
        search_text = self.reservation_search.get().strip().upper()

        # Önce mevcut tabloyu temizliyoruz.
        self.reservation_tree.delete(
            *self.reservation_tree.get_children()
        )

        customers = self.hotel.get_customers()

        # Rezervasyon numarası arama metnini içeriyorsa ilgili satırı gösteriyoruz.
        for reservation in self.hotel.get_reservations():
            if search_text in reservation.reservation_id.upper():
                customer = next(
                    (
                        item for item in customers
                        if item.customer_id == reservation.customer_id
                    ),
                    None
                )

                self.reservation_tree.insert(
                    "",
                    "end",
                    values=(
                        reservation.reservation_id,
                        reservation.room_number,
                        customer.full_name if customer else "Bilinmiyor",
                        reservation.check_in.strftime("%d.%m.%Y"),
                        reservation.check_out.strftime("%d.%m.%Y"),
                        reservation.guest_count,
                        f"{reservation.total_price:,.2f} TL",
                        "AKTİF" if reservation.status == "active"
                        else "İPTAL"
                    )
                )

    def cancel_admin_reservation(self):
        # İptal edilecek rezervasyonun tabloda seçilip seçilmediğini kontrol ediyoruz.
        selection = self.reservation_tree.selection()

        if not selection:
            messagebox.showwarning(
                "Rezervasyon Seçilmedi",
                "Lütfen iptal etmek istediğiniz rezervasyonu seçin."
            )
            return

        # Seçilen satırdan rezervasyon numarasını alıyoruz.
        reservation_id = self.reservation_tree.item(
            selection[0], "values"
        )[0]

        # İptal işleminden önce kullanıcıdan onay istiyoruz.
        answer = messagebox.askyesno(
            "Rezervasyon İptali",
            f"{reservation_id} numaralı rezervasyon iptal edilsin mi?"
        )

        if not answer:
            return

        try:
            # İptal işlemini Hotel sınıfındaki metoda iletiyoruz.
            self.hotel.cancel_reservation(reservation_id)

            # İşlemden sonra rezervasyon listesini yeniliyoruz.
            self.refresh_reservations()

            messagebox.showinfo(
                "İşlem Başarılı",
                "Rezervasyon iptal edildi."
            )

        except ValueError as error:
            messagebox.showerror(
                "İptal Edilemedi",
                str(error)
            )

    # ==================================================
    # 5. MÜŞTERİ YÖNETİMİ
    # ==================================================

    def show_customers(self):
        # Müşteri yönetimi ekranını açıyoruz.
        self.clear_page()
        self.create_page_header("MÜŞTERİ YÖNETİMİ")

        # Üst araç çubuğu
        toolbar = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        toolbar.pack(fill="x", padx=35, pady=12)

        # Arama alanında gösterilecek açıklama metni.
        self.customer_search_placeholder = (
            "Müşteri adı, telefon, müşteri, rezervasyon veya oda no ara..."
        )

        self.customer_search = tk.Entry(
            toolbar,
            bg=self.colors["surface_light"],
            fg=self.colors["muted"],
            insertbackground=self.colors["white"],
            relief="flat",
            font=("Segoe UI", 10)
        )
        self.customer_search.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10
        )

        self.customer_search.insert(
            0,
            self.customer_search_placeholder
        )

        # Arama alanına odaklanma ve Enter tuşu olaylarını bağlıyoruz.
        self.customer_search.bind(
            "<FocusIn>",
            self.customer_search_focus_in
        )
        self.customer_search.bind(
            "<FocusOut>",
            self.customer_search_focus_out
        )
        self.customer_search.bind(
            "<Return>",
            lambda event: self.search_customers()
        )

        self.create_button(
            toolbar,
            "ARA",
            self.search_customers
        ).pack(side="left", padx=8)

        self.create_button(
            toolbar,
            "TÜMÜNÜ GÖSTER",
            self.refresh_customers,
            primary=False
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            toolbar,
            "← YÖNETİM MERKEZİ",
            self.show_dashboard,
            primary=False
        ).pack(side="right")

        # Tablo
        table_frame = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=10
        )

        # Müşteri bilgileri ve müşterinin rezervasyon özetini gösterecek sütunlar.
        columns = (
            "id",
            "name",
            "phone",
            "reservation_count",
            "reservation_ids",
            "rooms",
            "dates"
        )

        headings = (
            "MÜŞTERİ NO",
            "AD SOYAD",
            "TELEFON",
            "REZERVASYON",
            "REZERVASYON NO",
            "ODA NO",
            "KONAKLAMA TARİHLERİ"
        )

        self.customer_tree = self.create_treeview(
            table_frame,
            columns,
            headings
        )

        # Sütunların genişliklerini ayarlıyoruz.
        widths = {
            "id": 110,
            "name": 150,
            "phone": 120,
            "reservation_count": 105,
            "reservation_ids": 190,
            "rooms": 100,
            "dates": 230
        }

        for column, width in widths.items():
            self.customer_tree.column(
                column,
                width=width,
                minwidth=width,
                stretch=False,
                anchor="center"
            )

        # Yatay kaydırma
        self.customer_tree.configure(
            height=13
        )

        # Müşteri satırına çift tıklandığında ayrıntı penceresini açıyoruz.
        self.customer_tree.bind(
            "<Double-1>",
            self.show_customer_reservation_details
        )

        self.refresh_customers()

        tk.Label(
            self,
            text="Müşterinin tüm rezervasyon detaylarını görmek için satıra çift tıklayın.",
            font=("Segoe UI", 9),
            fg=self.colors["muted"],
            bg=self.colors["background"]
        ).pack(pady=(0, 12))

    def customer_search_focus_in(self, event=None):
        # Kullanıcı arama alanına tıkladığında açıklama metnini temizliyoruz.
        if (
            self.customer_search.get()
            == self.customer_search_placeholder
        ):
            self.customer_search.delete(0, "end")
            self.customer_search.configure(
                fg=self.colors["white"]
            )

    def customer_search_focus_out(self, event=None):
        # Arama alanı boş bırakılırsa açıklama metnini tekrar gösteriyoruz.
        if not self.customer_search.get().strip():
            self.customer_search.delete(0, "end")
            self.customer_search.insert(
                0,
                self.customer_search_placeholder
            )
            self.customer_search.configure(
                fg=self.colors["muted"]
            )

    def _get_customer_reservations(self, customer_id):
        # Müşteri numarasına göre o müşterinin bütün rezervasyonlarını buluyoruz.
        return [
            reservation
            for reservation in self.hotel.get_reservations()
            if reservation.customer_id == customer_id
        ]

    def _customer_row_values(self, customer):
        # Müşteriye ait rezervasyonları alıyoruz.
        reservations = self._get_customer_reservations(
            customer.customer_id
        )

        # Bir müşterinin birden fazla rezervasyonu varsa numaraları birleştiriyoruz.
        reservation_ids = ", ".join(
            str(reservation.reservation_id)
            for reservation in reservations
        ) or "-"

        # Müşterinin rezervasyon yaptığı oda numaralarını birleştiriyoruz.
        room_numbers = ", ".join(
            str(reservation.room_number)
            for reservation in reservations
        ) or "-"

        # Giriş ve çıkış tarihlerini okunabilir biçimde hazırlıyoruz.
        stay_dates = " | ".join(
            (
                reservation.check_in.strftime("%d.%m.%Y")
                + " - "
                + reservation.check_out.strftime("%d.%m.%Y")
            )
            for reservation in reservations
        ) or "-"

        # Tabloya eklenecek müşteri satırını döndürüyoruz.
        return (
            customer.customer_id,
            customer.full_name,
            customer.phone,
            len(reservations),
            reservation_ids,
            room_numbers,
            stay_dates
        )

    def refresh_customers(self):
        # Müşteri tablosundaki eski satırları temizliyoruz.
        self.customer_tree.delete(
            *self.customer_tree.get_children()
        )

        # Kayıtlı tüm müşterileri tabloya yeniden ekliyoruz.
        for customer in self.hotel.get_customers():
            self.customer_tree.insert(
                "",
                "end",
                values=self._customer_row_values(customer)
            )

    def search_customers(self):
        # Arama metnini alıp büyük/küçük harf duyarsız hale getiriyoruz.
        search_text = self.customer_search.get().strip().casefold()

        if (
            search_text
            == self.customer_search_placeholder.casefold()
        ):
            search_text = ""

        # Arama sonuçlarını göstermek için tabloyu temizliyoruz.
        self.customer_tree.delete(
            *self.customer_tree.get_children()
        )

        # Müşterileri ve onlara ait rezervasyon bilgilerini tarıyoruz.
        for customer in self.hotel.get_customers():

            reservations = self._get_customer_reservations(
                customer.customer_id
            )

            # Aranabilecek müşteri bilgilerini listeye ekliyoruz.
            searchable_values = [
                customer.customer_id,
                customer.full_name,
                customer.phone
            ]

            # Rezervasyon numarası, oda numarası ve tarihleri de aramaya dahil ediyoruz.
            for reservation in reservations:
                searchable_values.extend([
                    reservation.reservation_id,
                    str(reservation.room_number),
                    reservation.check_in.strftime("%d.%m.%Y"),
                    reservation.check_out.strftime("%d.%m.%Y")
                ])

            # Arama metni bilgilerden herhangi birinde bulunuyorsa eşleşme kabul ediyoruz.
            matches = (
                not search_text
                or any(
                    search_text in str(value).casefold()
                    for value in searchable_values
                )
            )

            if matches:
                self.customer_tree.insert(
                    "",
                    "end",
                    values=self._customer_row_values(customer)
                )

    def show_customer_reservation_details(self, event=None):
        # Ayrıntısı görüntülenecek müşteri satırını alıyoruz.
        selection = self.customer_tree.selection()

        if not selection:
            return

        # Seçilen satırdaki müşteri numarasını buluyoruz.
        customer_id = self.customer_tree.item(
            selection[0],
            "values"
        )[0]

        # Müşteri numarası üzerinden müşteri nesnesini buluyoruz.
        customer = next(
            (
                item for item in self.hotel.get_customers()
                if item.customer_id == customer_id
            ),
            None
        )

        if customer is None:
            messagebox.showerror(
                "Hata",
                "Müşteri kaydı bulunamadı."
            )
            return

        # Seçilen müşterinin bütün rezervasyonlarını alıyoruz.
        reservations = self._get_customer_reservations(
            customer.customer_id
        )

        # Ayrıntı penceresi
        window = tk.Toplevel(self)
        window.title("MÜŞTERİ AYRINTILARI")
        window.geometry("900x560")
        window.minsize(780, 450)
        window.configure(bg=self.colors["background"])
        window.transient(self)

        # Ayrıntı penceresini ekranın ortasına yerleştiriyoruz.
        window.update_idletasks()

        width = 900
        height = 560

        x = (
            window.winfo_screenwidth() - width
        ) // 2

        y = (
            window.winfo_screenheight() - height
        ) // 2

        window.geometry(
            f"{width}x{height}+{max(0, x)}+{max(0, y)}"
        )

        window.grab_set()

        # Başlık
        tk.Label(
            window,
            text="MÜŞTERİ AYRINTILARI",
            font=("Georgia", 22, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["background"]
        ).pack(pady=(22, 15))

        # Müşteri bilgileri
        info_frame = tk.Frame(
            window,
            bg=self.colors["surface"],
            highlightbackground="#34445A",
            highlightthickness=1
        )
        info_frame.pack(
            fill="x",
            padx=30,
            pady=8
        )

        # Müşterinin temel bilgilerini tek bir metin alanında birleştiriyoruz.
        info_text = (
            f"Müşteri No: {customer.customer_id}\n"
            f"Ad Soyad: {customer.full_name}\n"
            f"Telefon: {customer.phone}\n"
            f"Toplam Rezervasyon: {len(reservations)}"
        )

        tk.Label(
            info_frame,
            text=info_text,
            font=("Segoe UI", 10),
            justify="left",
            anchor="w",
            fg=self.colors["white"],
            bg=self.colors["surface"]
        ).pack(
            fill="x",
            padx=20,
            pady=14
        )

        tk.Label(
            window,
            text="REZERVASYON GEÇMİŞİ",
            font=("Segoe UI", 12, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["background"]
        ).pack(anchor="w", padx=30, pady=(12, 8))

        # Rezervasyon tablosu
        detail_frame = tk.Frame(
            window,
            bg=self.colors["background"]
        )
        detail_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=5
        )

        # Müşterinin rezervasyon geçmişini ayrı bir tabloda gösteriyoruz.
        detail_tree = self.create_treeview(
            detail_frame,
            (
                "reservation_id",
                "room",
                "checkin",
                "checkout",
                "guests",
                "total",
                "status"
            ),
            (
                "REZERVASYON NO",
                "ODA NO",
                "GİRİŞ",
                "ÇIKIŞ",
                "MİSAFİR",
                "TOPLAM",
                "DURUM"
            )
        )

        # Ayrıntı tablosunun sütun genişliklerini ayarlıyoruz.
        for column, width in {
            "reservation_id": 145,
            "room": 75,
            "checkin": 105,
            "checkout": 105,
            "guests": 75,
            "total": 125,
            "status": 90
        }.items():
            detail_tree.column(
                column,
                width=width,
                anchor="center"
            )

        # Müşteriye ait rezervasyonları ayrıntı tablosuna ekliyoruz.
        for reservation in reservations:
            detail_tree.insert(
                "",
                "end",
                values=(
                    reservation.reservation_id,
                    reservation.room_number,
                    reservation.check_in.strftime("%d.%m.%Y"),
                    reservation.check_out.strftime("%d.%m.%Y"),
                    reservation.guest_count,
                    f"{reservation.total_price:,.2f} TL",
                    (
                        "AKTİF"
                        if reservation.status == "active"
                        else "İPTAL"
                    )
                )
            )

        # Müşterinin rezervasyonu yoksa bilgilendirme mesajı gösteriyoruz.
        if not reservations:
            tk.Label(
                detail_frame,
                text="Bu müşteriye ait henüz rezervasyon bulunmuyor.",
                font=("Segoe UI", 10),
                fg=self.colors["muted"],
                bg=self.colors["background"]
            ).pack(pady=25)

        # Ayrıntı penceresini kapatma butonu.
        self.create_button(
            window,
            "KAPAT",
            window.destroy,
            primary=False
        ).pack(pady=14)
