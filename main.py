
import tkinter as tk
from tkinter import ttk
# Otel sisteminin iş mantığını içe aktarıyoruz.
from core.hotel import Hotel
# Müşteri rezervasyon panelini içe aktarıyoruz.
from ui.customer_panel import CustomerPanel
from ui.admin_panel import AdminPanel



# ==========================================================
# HOTELAPP SINIFI
# ==========================================================
# Uygulamamızın ana sınıfıdır.
#
# tk.Tk sınıfından miras alır. Böylece Tkinter ana
# penceresinin özelliklerini kullanabiliriz.
#
# Ana ekran, müşteri paneli ve yönetici paneli bu sınıf
# üzerinden yönetilecektir.
# ==========================================================

class HotelApp(tk.Tk):

    def __init__(self):
        # Üst sınıf olan tk.Tk'nın kurucusunu çalıştırır.
        # Böylece ana uygulama penceresi oluşturulur.
        super().__init__()
        self.state("zoomed")

        # --------------------------------------------------
        # PENCERE AYARLARI
        # --------------------------------------------------
        # Uygulamanın başlığını, boyutlarını ve arka plan
        # rengini belirliyoruz.

        self.title("LUMIÈRE | Hotel Reservation")
        self.geometry("1200x750")
        self.minsize(1000, 650)
        self.configure(bg="#101827")
        

        # --------------------------------------------------
        # RENK PALETİ
        # --------------------------------------------------
        # Uygulamanın tüm ekranlarında kullanacağımız
        # renkleri tek bir sözlük içerisinde tutuyoruz.
        #
        # Böylece tasarım değişikliği yapmak istediğimizde
        # renkleri tek bir yerden güncelleyebiliriz.

        self.colors = {
            "background": "#101827",
            "surface": "#192538",
            "surface_light": "#22334A",
            "gold": "#D6B36A",
            "white": "#FFFFFF",
            "muted": "#A6B0C0",
            "success": "#42B883"
        }

        # --------------------------------------------------
        # OTEL SİSTEMİNİ UYGULAMAYA BAĞLAMA
        # --------------------------------------------------
        # Hotel sınıfından bir nesne oluşturuyoruz.
        # Böylece müşteri ve yönetici ekranları aynı otel
        # verilerine bu nesne üzerinden erişebilecek.
        self.hotel = Hotel()

        # Tkinter ttk bileşenlerinin görünümlerini ayarlar.
        self.configure_styles()

        # --------------------------------------------------
        # ANA İÇERİK ALANI
        # --------------------------------------------------
        # Uygulamadaki sayfalar bu ana Frame içerisinde
        # gösterilecektir.
        #
        # Frame, diğer arayüz bileşenlerini gruplamak için
        # kullanılan bir Tkinter kapsayıcı bileşenidir.

        self.container = tk.Frame(
            self,
            bg=self.colors["background"]
        )
        self.container.pack(fill="both", expand=True)

        # O anda açık olan sayfayı takip eder.
        # Başlangıçta henüz bir sayfa oluşturulmamıştır.
        self.current_page = None

        # Uygulama açıldığında ana giriş ekranını gösterir.
        self.show_home()

    # ======================================================
    # CONFIGURE_STYLES METODU
    # ======================================================
    # ttk bileşenlerinin görünümünü düzenler.
    #
    # ttk.Style kullanarak Combobox gibi bileşenlerin
    # renklerini ve tasarım özelliklerini belirliyoruz.
    # ======================================================

    def configure_styles(self):

        style = ttk.Style(self)

        # "clam" teması, ttk bileşenlerinin görünümünü
        # daha ayrıntılı özelleştirmemize yardımcı olur.
        style.theme_use("clam")

        # Combobox bileşeninin renk ayarları.
        style.configure(
            "TCombobox",
            fieldbackground=self.colors["surface"],
            background=self.colors["surface"],
            foreground=self.colors["white"],
            arrowcolor=self.colors["gold"]
        )

    # ======================================================
    # CLEAR_PAGE METODU
    # ======================================================
    # Ekranda açık olan mevcut sayfayı temizler.
    #
    # Böylece yeni bir panele geçerken eski sayfanın
    # bileşenleri ekranda kalmaz.
    # ======================================================

    def clear_page(self):

        if self.current_page is not None:
            self.current_page.destroy()

    # ======================================================
    # CREATE_BUTTON METODU
    # ======================================================
    # Uygulama içerisinde tekrar tekrar kullanabileceğimiz
    # özel bir buton oluşturur.
    #
    # Parametreler:
    # parent : Butonun yerleştirileceği kapsayıcı.
    # text   : Buton üzerinde görünecek yazı.
    # command: Butona tıklandığında çalışacak fonksiyon.
    # bg     : Butonun arka plan rengi.
    # fg     : Butonun yazı rengi.
    #
    # Bu metot kod tekrarını azaltır ve tasarım bütünlüğü
    # sağlar.
    # ======================================================

    def create_button(self, parent, text, command,
                      bg=None, fg=None):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg or self.colors["gold"],
            fg=fg or self.colors["background"],
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            activebackground="#E6C77E",
            activeforeground=self.colors["background"],
            padx=22,
            pady=12
        )

    # ======================================================
    # SHOW_HOME METODU
    # ======================================================
    # Uygulamanın ana giriş ekranını oluşturur.
    #
    # Kullanıcı bu ekranda:
    # - Otelimizin adını ve tanıtımını görür.
    # - Oda Rezervasyonu butonuyla müşteri paneline geçer.
    # - Yönetici Girişi butonuyla yönetici ekranına geçer.
    # ======================================================

    def show_home(self):

        # Önce ekranda açık olan eski sayfayı temizler.
        self.clear_page()

        # Ana giriş sayfasının Frame bileşenini oluşturur.
        self.current_page = tk.Frame(
            self.container,
            bg=self.colors["background"]
        )
        self.current_page.pack(fill="both", expand=True)

        # --------------------------------------------------
        # ÜST MENÜ / HEADER
        # --------------------------------------------------
        # Otelin logosunu ve kısa tanıtım yazısını gösterir.

        header = tk.Frame(
            self.current_page,
            bg=self.colors["background"],
            height=85
        )
        header.pack(fill="x", padx=65, pady=25)

        # Frame'in yüksekliğinin içerik nedeniyle değişmesini
        # engeller.
        header.pack_propagate(False)

        # Otel logosu.
        logo = tk.Label(
            header,
            text="LUMIÈRE",
            font=("Georgia", 25, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["background"]
        )
        logo.pack(side="left", pady=15)

        # Logo yanında gösterilen kısa tanıtım yazısı.
        subtitle = tk.Label(
            header,
            text="HOTEL & RESORT",
            font=("Segoe UI", 8),
            fg=self.colors["muted"],
            bg=self.colors["background"]
        )
        subtitle.pack(side="left", padx=12, pady=22)

        # --------------------------------------------------
        # ANA KARŞILAMA ALANI / HERO SECTION
        # --------------------------------------------------
        # Kullanıcının ilk karşılaştığı büyük tanıtım alanıdır.
        # Otelin sloganı ve karşılama metni burada gösterilir.

        hero = tk.Frame(
            self.current_page,
            bg=self.colors["surface"],
            highlightbackground="#34445A",
            highlightthickness=1
        )
        hero.pack(
            fill="both",
            expand=True,
            padx=65,
            pady=(10, 35)
        )

        # Karşılama alanındaki yazıları ve butonları
        # bir arada tutan içerik Frame'i.
        content = tk.Frame(
            hero,
            bg=self.colors["surface"]
        )
        content.place(relx=0.5, rely=0.45, anchor="center")

        # Otelin sloganı.
        tk.Label(
            content,
            text="LUXURY • COMFORT • EXPERIENCE",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["gold"],
            bg=self.colors["surface"]
        ).pack(pady=(0, 18))

        # Ana karşılama başlığı.
        tk.Label(
            content,
            text="Hayalinizdeki Konaklama",
            font=("Georgia", 34, "bold"),
            fg=self.colors["white"],
            bg=self.colors["surface"]
        ).pack(pady=8)

        # Başlığın altında gösterilen açıklama.
        tk.Label(
            content,
            text="Sizin için özenle tasarlanmış bir konaklama deneyimi.",
            font=("Segoe UI", 12),
            fg=self.colors["muted"],
            bg=self.colors["surface"]
        ).pack(pady=10)

        # --------------------------------------------------
        # GİRİŞ SEÇENEKLERİ
        # --------------------------------------------------
        # Müşteri ve yönetici giriş butonlarını bir arada
        # tutmak için ayrı bir Frame oluşturuyoruz.

        buttons = tk.Frame(
            content,
            bg=self.colors["surface"]
        )
        buttons.pack(pady=35)

        # Müşteri paneline yönlendiren buton.
        self.create_button(
            buttons,
            "Oda Rezervasyonu",
            self.show_customer,
        ).pack(side="left", padx=10)

        # Yönetici giriş ekranına yönlendiren buton.
        self.create_button(
            buttons,
            "Yönetici Girişi",
            self.show_admin,
            bg=self.colors["surface_light"],
            fg=self.colors["white"]
        ).pack(side="left", padx=10)

        # --------------------------------------------------
        # ALT BİLGİ / FOOTER
        # --------------------------------------------------
        # Sayfanın en altında telif ve marka bilgisini
        # gösterir.

        tk.Label(
            self.current_page,
            text="© 2026 LUMIÈRE HOTEL | ALL RIGHTS RESERVED",
            font=("Segoe UI", 8),
            fg=self.colors["muted"],
            bg=self.colors["background"]
        ).pack(pady=(0, 15))

    # ======================================================
    # SHOW_CUSTOMER METODU
    # ======================================================
    # Müşteri panelini açar.
    #
    # Şimdilik geçici bir ekran oluşturuyoruz.
    # İlerleyen aşamada oda arama, rezervasyon oluşturma,
    # rezervasyon sorgulama ve iptal işlemleri eklenecektir.
    # ======================================================

    def show_customer(self):

    # Önce mevcut ekranı temizliyoruz.
        self.clear_page()

        # Müşteri panelini oluşturuyoruz.
        self.current_page = CustomerPanel(
            parent=self.container,
            hotel=self.hotel,
            colors=self.colors,
            on_home=self.show_home
        )

        # Paneli ana pencereye yerleştiriyoruz.
        self.current_page.pack(
            fill="both",
            expand=True
    )
    # ======================================================
    # SHOW_ADMIN METODU
    # ======================================================
    # Yönetici giriş ekranını açar.
    #
    # İlerleyen aşamada kullanıcı adı ve şifre kontrolü,
    # yönetici paneli ve otel yönetim işlemleri eklenecektir.
    # ======================================================

    def show_admin(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        admin_panel = AdminPanel(
            parent=self.container,
            hotel=self.hotel,
            colors=self.colors,
            on_home=self.show_home
        )

        admin_panel.pack(fill="both", expand=True)


# ==========================================================
# PROGRAMIN BAŞLANGIÇ NOKTASI
# ==========================================================
# Bu kontrol, dosyanın doğrudan çalıştırılıp
# çalıştırılmadığını kontrol eder.
#
# Dosya doğrudan çalıştırılırsa:
# 1. HotelApp sınıfından uygulama nesnesi oluşturulur.
# 2. Tkinter ana penceresi açılır.
# 3. mainloop() ile uygulamanın olay döngüsü başlatılır.
#
# Olay döngüsü, buton tıklamaları ve kullanıcı etkileşimleri
# gibi işlemlerin sürekli takip edilmesini sağlar.
# ==========================================================

if __name__ == "__main__":

    # Uygulamanın ana nesnesini oluşturur.
    app = HotelApp()

    # Tkinter uygulamasını çalışır durumda tutar.
    app.mainloop()
