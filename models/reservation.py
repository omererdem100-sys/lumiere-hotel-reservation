
from dataclasses import dataclass
from datetime import date


@dataclass
class Reservation:
    # Rezervasyona ait temel bilgiler.
    reservation_id: str
    customer_id: str
    room_number: int
    check_in: date
    check_out: date
    guest_count: int
    price_per_night: float
    status: str = "active"

    def __post_init__(self):
        # Çıkış tarihi giriş tarihinden sonra olmalıdır.
        if self.check_out <= self.check_in:
            raise ValueError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")

        # Misafir sayısı en az bir olmalıdır.
        if self.guest_count < 1:
            raise ValueError("Misafir sayısı en az 1 olmalıdır.")

        # Oda fiyatı negatif olamaz.
        if self.price_per_night < 0:
            raise ValueError("Oda fiyatı negatif olamaz.")

        # Rezervasyon durumu kontrol edilir.
        if self.status not in ["active", "cancelled"]:
            raise ValueError("Geçersiz rezervasyon durumu.")

    @property
    def nights(self):
        # Giriş ve çıkış tarihleri arasındaki gece sayısını hesaplar.
        return (self.check_out - self.check_in).days

    @property
    def total_price(self):
        # Sabit gecelik fiyatı gece sayısıyla çarpar.
        return self.nights * self.price_per_night

    def cancel(self):
        # Rezervasyonu iptal durumuna getirir.
        self.status = "cancelled"

    def to_dict(self):
        # Nesneyi JSON dosyasına kaydedilebilecek sözlüğe dönüştürür.
        return {
            "reservation_id": self.reservation_id,
            "customer_id": self.customer_id,
            "room_number": self.room_number,
            "check_in": self.check_in.isoformat(),
            "check_out": self.check_out.isoformat(),
            "guest_count": self.guest_count,
            "price_per_night": self.price_per_night,
            "status": self.status
        }

    @classmethod
    def from_dict(cls, data):
        # JSON verilerinden Reservation nesnesi oluşturur.
        return cls(
            reservation_id=data["reservation_id"],
            customer_id=data["customer_id"],
            room_number=data["room_number"],
            check_in=date.fromisoformat(data["check_in"]),
            check_out=date.fromisoformat(data["check_out"]),
            guest_count=data["guest_count"],
            price_per_night=data["price_per_night"],
            status=data.get("status", "active")
        )

    def __str__(self):
        # Rezervasyon bilgilerini okunabilir metne dönüştürür.
        return (
            f"{self.reservation_id} - "
            f"Oda: {self.room_number} - "
            f"Toplam: {self.total_price:.2f} TL"
        )
