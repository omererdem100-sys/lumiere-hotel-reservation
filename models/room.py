
from dataclasses import dataclass, asdict


# ==========================================================
# ROOM SINIFI
# ==========================================================
# Bu sınıf otel içerisindeki odaları temsil eder.
#
# Oda bilgilerini yalnızca sözlük olarak tutmak yerine
# Python nesneleri olarak yönetiyoruz.
#
# Bu yaklaşım OOP (Nesne Yönelimli Programlama)
# prensiplerini uygulamamızı sağlar.
# ==========================================================

@dataclass
class Room:

    # Odanın numarası
    room_number: int

    # Odanın türü (Standart, Deluxe, Suite vb.)
    room_type: str

    # Odanın maksimum kişi kapasitesi
    capacity: int

    # Odanın bir gecelik konaklama ücreti
    price_per_night: float

    # ------------------------------------------------------
    # TO_DICT METODU
    # ------------------------------------------------------
    # Room nesnesini sözlük (dictionary) yapısına dönüştürür.
    #
    # JSON dosyalarına Python nesnelerini doğrudan
    # kaydedemediğimiz için bu dönüşüme ihtiyaç duyarız.
    # ------------------------------------------------------

    def to_dict(self):
        return asdict(self)

    # ------------------------------------------------------
    # FROM_DICT METODU
    # ------------------------------------------------------
    # JSON dosyasından okunan sözlük verisini tekrar
    # bir Room nesnesine dönüştürür.
    #
    # Böylece kayıtlı odaları program içerisinde
    # nesne olarak kullanabiliriz.
    # ------------------------------------------------------

    @classmethod
    def from_dict(cls, data):
        return cls(
            room_number=int(data["room_number"]),
            room_type=data["room_type"],
            capacity=int(data["capacity"]),
            price_per_night=float(data["price_per_night"])
        )

    # ------------------------------------------------------
    # STR METODU
    # ------------------------------------------------------
    # Oda nesnesi ekrana yazdırıldığında bilgilerin
    # okunabilir ve düzenli görünmesini sağlar.
    # ------------------------------------------------------

    def __str__(self):
        return (
            f"Oda {self.room_number} | "
            f"{self.room_type} | "
            f"Kapasite: {self.capacity} kişi | "
            f"Gecelik: {self.price_per_night:.2f} TL"
        )


# ==========================================================
# NEDEN BU YAPIYI KULLANIYORUZ?
# ==========================================================
# - Oda bilgilerini nesneler üzerinden yönetiyoruz.
# - JSON kayıtları için sözlük dönüşümü yapabiliyoruz.
# - Kod tekrarını azaltıyoruz.
# - OOP gereksinimini karşılıyoruz.
# - Projenin diğer bölümlerinde Room sınıfını
#   tekrar kullanabiliyoruz.
# ==========================================================
