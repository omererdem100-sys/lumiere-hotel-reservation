
from dataclasses import dataclass, asdict


# ==========================================================
# CUSTOMER SINIFI
# ==========================================================
# Bu sınıf otelimizde rezervasyon yapan müşterileri temsil eder.
#
# Her müşterinin kendine ait bir müşteri ID'si bulunur.
# Müşterinin adı, soyadı ve telefon numarası bu sınıfta tutulur.
#
# Müşteri bilgilerini Python nesneleri olarak yöneterek
# OOP (Nesne Yönelimli Programlama) yapısını kullanıyoruz.
# ==========================================================

@dataclass
class Customer:

    # Müşteriye özel benzersiz kimlik numarası.
    # Her müşterinin ID'si birbirinden farklı olmalıdır.
    customer_id: str

    # Müşterinin adı.
    first_name: str

    # Müşterinin soyadı.
    last_name: str

    # Müşterinin telefon numarası.
    # String kullanıyoruz çünkü telefon numaralarında
    # baştaki sıfır kaybolmamalıdır.
    phone: str

    # ------------------------------------------------------
    # TO_DICT METODU
    # ------------------------------------------------------
    # Customer nesnesini sözlük (dictionary) yapısına
    # dönüştürür.
    #
    # Bu dönüşüm sayesinde müşteri bilgilerini JSON
    # dosyasına kaydedebiliriz.
    # ------------------------------------------------------

    def to_dict(self):
        return asdict(self)

    # ------------------------------------------------------
    # FROM_DICT METODU
    # ------------------------------------------------------
    # JSON dosyasından okunan sözlük verisini tekrar
    # Customer nesnesine dönüştürür.
    #
    # Böylece program yeniden açıldığında kayıtlı
    # müşterileri nesne olarak kullanabiliriz.
    # ------------------------------------------------------

    @classmethod
    def from_dict(cls, data):
        return cls(
            customer_id=str(data["customer_id"]),
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=str(data["phone"])
        )

    # ------------------------------------------------------
    # FULL_NAME ÖZELLİĞİ
    # ------------------------------------------------------
    # Müşterinin adını ve soyadını birleştirerek döndürür.
    #
    # Örneğin:
    # first_name = "Ahmet"
    # last_name = "Yılmaz"
    # Sonuç = "Ahmet Yılmaz"
    #
    # @property sayesinde bu metodu customer.full_name
    # şeklinde kullanabiliriz.
    # ------------------------------------------------------

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    # ------------------------------------------------------
    # STR METODU
    # ------------------------------------------------------
    # Müşteri nesnesi ekrana yazdırıldığında bilgilerin
    # okunabilir biçimde görünmesini sağlar.
    # ------------------------------------------------------

    def __str__(self):
        return (
            f"Müşteri ID: {self.customer_id} | "
            f"Ad Soyad: {self.full_name} | "
            f"Telefon: {self.phone}"
        )


# ==========================================================
# NEDEN BU YAPIYI KULLANIYORUZ?
# ==========================================================
# - Müşteri bilgilerini nesneler üzerinden yönetiyoruz.
# - Her müşteriye benzersiz bir ID veriyoruz.
# - JSON dosyalarına kayıt yapabiliyoruz.
# - Kayıtlı müşterileri tekrar nesneye dönüştürebiliyoruz.
# - full_name özelliği ile ad ve soyadı kolayca
#   birleştirebiliyoruz.
# - OOP gereksinimini karşılıyoruz.
# ==========================================================
