
import json
from pathlib import Path
from datetime import date

# Projede kullanılan veri modellerini içe aktarıyoruz.
# Bu sınıflar, JSON verilerini Python nesnelerine dönüştürmemizi sağlar.
from models.room import Room
from models.customer import Customer
from models.reservation import Reservation


# ==========================================================
# HOTEL SINIFI
# ==========================================================
# Otelin oda, müşteri ve rezervasyon işlemlerini yönetir.
# JSON dosyalarından veri okur ve dosyalara veri kaydeder.
# Uygulamanın temel veri yönetim katmanını oluşturur.
# ==========================================================

class Hotel:

    def __init__(self):

        # Projenin ana klasörünün yolunu belirliyoruz.
        # Böylece dosya yolları bilgisayardan bilgisayara değişse bile
        # uygulama kendi klasör yapısı içerisinde çalışabilir.
        self.base_path = Path(__file__).resolve().parent.parent
        self.data_path = self.base_path / "data"

        # Uygulamanın kullandığı JSON dosyalarının konumlarını belirliyoruz.
        self.rooms_file = self.data_path / "rooms.json"
        self.customers_file = self.data_path / "customers.json"
        self.reservations_file = self.data_path / "reservations.json"

        # Data klasörü henüz mevcut değilse oluşturuyoruz.
        # exist_ok=True sayesinde klasör zaten varsa hata oluşmaz.
        self.data_path.mkdir(parents=True, exist_ok=True)

        # Uygulama başlatıldığında kayıtlı verileri JSON dosyalarından yüklüyoruz.
        self.rooms = self._load_json(self.rooms_file)
        self.customers = self._load_json(self.customers_file)
        self.reservations = self._load_json(self.reservations_file)

        # JSON dosyalarından gelen sözlük verilerini ilgili model nesnelerine
        # dönüştürüyoruz. Böylece verilere nesne özellikleri üzerinden erişebiliriz.
        self.rooms = [
            Room.from_dict(data)
            for data in self.rooms
        ]

        self.customers = [
            Customer.from_dict(data)
            for data in self.customers
        ]

        self.reservations = [
            Reservation.from_dict(data)
            for data in self.reservations
        ]

        # Sistemde kayıtlı oda bulunmuyorsa varsayılan odaları oluşturuyoruz.
        if not self.rooms:
            self._create_default_rooms()

    # ======================================================
    # JSON OKUMA
    # ======================================================

    def _load_json(self, file_path):

        try:
            # Belirtilen JSON dosyasını UTF-8 kodlamasıyla açıyoruz.
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

                # Sistemimizde her veri dosyasının liste yapısında
                # olmasını bekliyoruz. Farklı bir veri yapısı varsa hata veriyoruz.
                if not isinstance(data, list):
                    raise ValueError(
                        f"{file_path.name} içerisinde liste bekleniyor."
                    )

                return data

        except FileNotFoundError:
            # Dosya henüz oluşturulmamışsa boş liste döndürüyoruz.
            return []

        except json.JSONDecodeError as error:
            # JSON dosyasının içeriği bozuksa anlaşılır bir hata mesajı oluşturuyoruz.
            raise ValueError(
                f"{file_path.name} dosyası okunamadı: {error}"
            )

    # ======================================================
    # JSON KAYDETME
    # ======================================================

    def _save_json(self, file_path, data):

        # Verileri belirtilen JSON dosyasına yazma modunda açıyoruz.
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                # Türkçe karakterlerin Unicode kodlarına dönüştürülmesini önlüyoruz.
                ensure_ascii=False,
                # JSON dosyasını daha okunabilir hale getirmek için girinti kullanıyoruz.
                indent=4
            )

    # ======================================================
    # TÜM VERİLERİ KAYDETME
    # ======================================================

    def save_all(self):

        # Oda nesnelerini sözlük formatına dönüştürerek JSON dosyasına kaydediyoruz.
        self._save_json(
            self.rooms_file,
            [room.to_dict() for room in self.rooms]
        )

        # Müşteri kayıtlarını JSON dosyasına kaydediyoruz.
        self._save_json(
            self.customers_file,
            [customer.to_dict() for customer in self.customers]
        )

        # Rezervasyon kayıtlarını JSON dosyasına kaydediyoruz.
        self._save_json(
            self.reservations_file,
            [reservation.to_dict() for reservation in self.reservations]
        )

    # ======================================================
    # VARSAYILAN ODALARI OLUŞTURMA
    # ======================================================

    def _create_default_rooms(self):

        # İlk kurulumda sistemin kullanılabilmesi için örnek odalar oluşturuyoruz.
        # Her odanın numarası, tipi, kapasitesi ve gecelik fiyatı belirlenmiştir.
        default_rooms = [
            Room(101, "Standard", 2, 2500),
            Room(102, "Standard", 2, 2500),
            Room(201, "Deluxe", 3, 4000),
            Room(202, "Deluxe", 3, 4000),
            Room(301, "Suite", 4, 6500)
        ]

        # Oluşturulan odaları mevcut oda listesine ekliyoruz.
        self.rooms.extend(default_rooms)

        # Varsayılan odaları kalıcı olması için JSON dosyalarına kaydediyoruz.
        self.save_all()

    # ======================================================
    # ODA EKLEME
    # ======================================================

    def add_room(self, room_number, room_type, capacity, price_per_night):

        # Formdan gelen verileri uygun veri tiplerine dönüştürüyoruz.
        room_number = int(room_number)
        capacity = int(capacity)
        price_per_night = float(price_per_night)

        # Oda numarasının pozitif olması gerektiğini kontrol ediyoruz.
        if room_number <= 0:
            raise ValueError("Oda numarası pozitif olmalıdır.")

        # Bir odanın en az bir kişilik kapasitesi olmalıdır.
        if capacity < 1:
            raise ValueError("Oda kapasitesi en az 1 olmalıdır.")

        # Oda fiyatının negatif girilmesini engelliyoruz.
        if price_per_night < 0:
            raise ValueError("Oda fiyatı negatif olamaz.")

        # Oda tipi alanının boş bırakılmasını engelliyoruz.
        if not room_type.strip():
            raise ValueError("Oda tipi boş bırakılamaz.")

        # Aynı oda numarasına sahip başka bir oda olup olmadığını kontrol ediyoruz.
        for room in self.rooms:
            if room.room_number == room_number:
                raise ValueError("Bu oda numarası zaten kayıtlı.")

        # Kontrollerden geçen bilgilerle yeni bir Room nesnesi oluşturuyoruz.
        new_room = Room(
            room_number,
            room_type.strip(),
            capacity,
            price_per_night
        )

        # Yeni odayı sisteme ekleyip tüm verileri kaydediyoruz.
        self.rooms.append(new_room)
        self.save_all()

        return new_room

    # ======================================================
    # ODALARI LİSTELEME
    # ======================================================

    def get_rooms(self):
        # Sistemde kayıtlı bütün oda nesnelerini döndürüyoruz.
        return self.rooms

    # ======================================================
    # MÜŞTERİ EKLEME
    # ======================================================

    def _normalize_phone(self, phone):
        # Telefon numarasındaki boşluk, tire ve parantez gibi
        # karakterleri kaldırarak yalnızca rakamları bırakıyoruz.
        # Bu işlem aynı telefon numarasının farklı biçimlerde girilmesini önler.
        return "".join(character for character in str(phone) if character.isdigit())

    def get_customer_by_phone(self, phone):
        # Telefon numarasına göre kayıtlı müşteriyi arıyoruz.
        # Karşılaştırma yapmadan önce her iki numarayı da standart hale getiriyoruz.
        normalized_phone = self._normalize_phone(phone)

        for customer in self.customers:
            if self._normalize_phone(customer.phone) == normalized_phone:
                return customer

        # Eşleşen müşteri bulunamazsa None döndürüyoruz.
        return None

    def add_customer(self, first_name, last_name, phone):

        # Kullanıcıdan alınan metinlerdeki gereksiz baştaki ve sondaki boşlukları temizliyoruz.
        first_name = first_name.strip()
        last_name = last_name.strip()

        # Telefon numarasını standart hale getiriyoruz.
        phone = self._normalize_phone(phone)

        # Ad ve soyad bilgilerinin boş bırakılmasını engelliyoruz.
        if not first_name or not last_name:
            raise ValueError("Ad ve soyad boş bırakılamaz.")

        # Telefon numarasının boş olup olmadığını kontrol ediyoruz.
        if not phone:
            raise ValueError("Telefon numarası boş bırakılamaz.")

        # Telefon numarasının 11 rakamdan oluşmasını zorunlu tutuyoruz.
        if not phone.isdigit() or len(phone) != 11:
            raise ValueError(
                "Telefon numarası 11 rakamdan oluşmalıdır."
            )

        # Aynı telefon numarasına sahip bir müşteri daha önce kaydedilmiş mi kontrol ediyoruz.
        existing_customer = self.get_customer_by_phone(phone)

        if existing_customer is not None:
            # Ad ve soyad karşılaştırmasında büyük/küçük harf farklarını
            # ve gereksiz boşlukları dikkate almıyoruz.
            existing_first_name = " ".join(existing_customer.first_name.split()).casefold()
            existing_last_name = " ".join(existing_customer.last_name.split()).casefold()
            new_first_name = " ".join(first_name.split()).casefold()
            new_last_name = " ".join(last_name.split()).casefold()

            # Telefon numarası aynı olmasına rağmen isimler farklıysa
            # yanlış müşteri kaydını önlemek için işlemi durduruyoruz.
            if (
                existing_first_name != new_first_name
                or existing_last_name != new_last_name
            ):
                raise ValueError(
                    "Bu telefon numarası başka bir müşteriye kayıtlı. "
                    "Lütfen telefon numarasını ve müşteri bilgilerini kontrol ediniz."
                )

            # Telefon ve isim bilgileri eşleşiyorsa yeni kayıt açmak yerine
            # mevcut müşteri nesnesini kullanıyoruz.
            return existing_customer

        # Yeni müşteri için benzersiz bir müşteri numarası oluşturuyoruz.
        customer_id = self._generate_id(
            self.customers,
            "customer_id",
            "CUST-"
        )

        # Müşteri bilgilerini kullanarak yeni bir Customer nesnesi oluşturuyoruz.
        new_customer = Customer(
            customer_id=customer_id,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )

        # Yeni müşteriyi listeye ekleyip JSON dosyalarına kaydediyoruz.
        self.customers.append(new_customer)
        self.save_all()

        return new_customer

    # ======================================================
    # BENZERSİZ ID OLUŞTURMA
    # ======================================================

    def _generate_id(self, records, field_name, prefix):

        # ID numaralarının 1001'den başlaması için başlangıç değerini belirliyoruz.
        highest_number = 1000

        # Mevcut kayıtların ID değerlerini tek tek inceliyoruz.
        for record in records:

            # getattr sayesinde alan adını parametre olarak kullanabiliyoruz.
            # Böylece aynı fonksiyon hem müşteri hem rezervasyon numarası üretebilir.
            record_id = getattr(record, field_name)

            # Yalnızca belirlenen ön eke sahip ID değerlerini işleme alıyoruz.
            if record_id.startswith(prefix):

                try:
                    # ID içerisindeki sayısal bölümü ayırıyoruz.
                    number = int(record_id.replace(prefix, ""))

                    # Bulduğumuz değer en yüksek numaradan büyükse güncelliyoruz.
                    if number > highest_number:
                        highest_number = number

                except ValueError:
                    # ID'nin sayısal bölümü geçersizse ilgili kaydı atlıyoruz.
                    continue

        # En büyük numaranın bir fazlasını kullanarak yeni ID oluşturuyoruz.
        return f"{prefix}{highest_number + 1}"

    # ======================================================
    # ODA BULMA
    # ======================================================

    def get_room(self, room_number):

        # Oda listesini tarayarak istenen oda numarasını arıyoruz.
        for room in self.rooms:

            if room.room_number == int(room_number):
                return room

        # Oda bulunamazsa None döndürüyoruz.
        return None

    # ======================================================
    # ODA MÜSAİTLİK KONTROLÜ
    # ======================================================

    def is_room_available(self, room_number, check_in, check_out):

        # Çıkış tarihinin giriş tarihinden sonra olmasını zorunlu tutuyoruz.
        if check_out <= check_in:
            raise ValueError(
                "Çıkış tarihi giriş tarihinden sonra olmalıdır."
            )

        # Kontrol edilmek istenen odayı buluyoruz.
        room = self.get_room(room_number)

        # Böyle bir oda bulunmuyorsa müsait kabul etmiyoruz.
        if room is None:
            return False

        # Seçilen odaya ait mevcut rezervasyonları kontrol ediyoruz.
        for reservation in self.reservations:

            # İptal edilmiş rezervasyonlar oda müsaitliğini etkilemez.
            if reservation.status != "active":
                continue

            # Başka odalara ait rezervasyonları kontrol dışında bırakıyoruz.
            if reservation.room_number != int(room_number):
                continue

            # İki rezervasyonun tarih aralıklarının çakışıp çakışmadığını kontrol ediyoruz.
            # Bir rezervasyonun çıkış günü, başka bir rezervasyonun giriş günü olabilir.
            if (
                check_in < reservation.check_out
                and check_out > reservation.check_in
            ):
                return False

        # Tarih aralığında çakışan aktif rezervasyon bulunmadıysa oda müsaittir.
        return True

    # ======================================================
    # REZERVASYON OLUŞTURMA
    # ======================================================

    def create_reservation(
        self,
        first_name,
        last_name,
        phone,
        room_number,
        check_in,
        check_out,
        guest_count
    ):

        # Tarihler arayüzden metin olarak gelirse date nesnesine dönüştürüyoruz.
        if isinstance(check_in, str):
            check_in = date.fromisoformat(check_in)

        if isinstance(check_out, str):
            check_out = date.fromisoformat(check_out)

        # Oda numarası ve kişi sayısını sayısal veri tipine dönüştürüyoruz.
        room_number = int(room_number)
        guest_count = int(guest_count)

        # Giriş ve çıkış tarihlerinin geçerliliğini kontrol ediyoruz.
        if check_out <= check_in:
            raise ValueError(
                "Çıkış tarihi giriş tarihinden sonra olmalıdır."
            )

        # Rezervasyon yapılmak istenen odayı buluyoruz.
        room = self.get_room(room_number)

        if room is None:
            raise ValueError("Seçilen oda bulunamadı.")

        # Misafir sayısının en az 1 olmasını ve oda kapasitesini aşmamasını sağlıyoruz.
        if guest_count < 1 or guest_count > room.capacity:
            raise ValueError(
                "Kişi sayısı oda kapasitesine uygun değil."
            )

        # Seçilen tarih aralığında odanın başka bir rezervasyona ayrılmadığını doğruluyoruz.
        if not self.is_room_available(
            room_number,
            check_in,
            check_out
        ):
            raise ValueError(
                "Seçilen oda bu tarihlerde müsait değil."
            )

        # Rezervasyonu gerçekleştirecek müşteriyi sisteme ekliyoruz.
        # Müşteri daha önce kayıtlıysa mevcut müşteri kaydı kullanılır.
        customer = self.add_customer(
            first_name,
            last_name,
            phone
        )

        # Her rezervasyon için benzersiz bir rezervasyon numarası üretiyoruz.
        reservation_id = self._generate_id(
            self.reservations,
            "reservation_id",
            "RES-"
        )

        # Doğrulanan bilgilerle yeni bir rezervasyon nesnesi oluşturuyoruz.
        # Gecelik oda fiyatını rezervasyon oluşturulduğu andaki değerden alıyoruz.
        new_reservation = Reservation(
            reservation_id=reservation_id,
            customer_id=customer.customer_id,
            room_number=room_number,
            check_in=check_in,
            check_out=check_out,
            guest_count=guest_count,
            price_per_night=room.price_per_night
        )

        # Rezervasyonu sisteme ekliyoruz ve tüm verileri kalıcı olarak kaydediyoruz.
        self.reservations.append(new_reservation)
        self.save_all()

        return new_reservation

    # ======================================================
    # REZERVASYON SORGULAMA
    # ======================================================

    def get_reservation(self, reservation_id):

        # Rezervasyon numarasına göre kayıtlar arasında arama yapıyoruz.
        for reservation in self.reservations:

            if reservation.reservation_id == reservation_id:
                return reservation

        # Numara ile eşleşen rezervasyon bulunamazsa None döndürüyoruz.
        return None

    # ======================================================
    # REZERVASYON GÜNCELLEME
    # ======================================================

    def update_reservation(
        self,
        reservation_id,
        room_number,
        check_in,
        check_out,
        guest_count
    ):
        """Mevcut aktif rezervasyonun oda, tarih ve kişi bilgilerini günceller."""

        # Güncellenecek rezervasyonu numarasına göre buluyoruz.
        reservation = self.get_reservation(reservation_id)

        if reservation is None:
            raise ValueError("Rezervasyon bulunamadı.")

        # İptal edilmiş rezervasyonların tekrar güncellenmesini engelliyoruz.
        if reservation.status != "active":
            raise ValueError("İptal edilmiş rezervasyon güncellenemez.")

        # Tarihler metin olarak geldiyse date nesnesine dönüştürüyoruz.
        # Geçersiz bir tarih girilmesi durumunda kullanıcıya hata bildiriyoruz.
        if isinstance(check_in, str):
            try:
                check_in = date.fromisoformat(check_in)
            except ValueError:
                raise ValueError("Giriş tarihi geçerli değil.")

        if isinstance(check_out, str):
            try:
                check_out = date.fromisoformat(check_out)
            except ValueError:
                raise ValueError("Çıkış tarihi geçerli değil.")

        # Oda numarası ve kişi sayısının sayısal değerler olmasını sağlıyoruz.
        try:
            room_number = int(room_number)
            guest_count = int(guest_count)
        except (TypeError, ValueError):
            raise ValueError("Oda numarası ve kişi sayısı sayısal olmalıdır.")

        # Güncellenen tarihlerin geçerli bir konaklama aralığı oluşturduğunu kontrol ediyoruz.
        if check_out <= check_in:
            raise ValueError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")

        # Yeni oda numarasına ait oda kaydını buluyoruz.
        room = self.get_room(room_number)

        if room is None:
            raise ValueError("Seçilen oda bulunamadı.")

        # Yeni misafir sayısının seçilen odanın kapasitesine uygunluğunu kontrol ediyoruz.
        if guest_count < 1 or guest_count > room.capacity:
            raise ValueError("Kişi sayısı seçilen odanın kapasitesine uygun değil.")

        # Yeni tarih ve oda bilgileriyle rezervasyon çakışması kontrolü yapıyoruz.
        for other_reservation in self.reservations:

            # Güncellemekte olduğumuz rezervasyonu kendi kendisiyle karşılaştırmıyoruz.
            if other_reservation.reservation_id == reservation_id:
                continue

            # İptal edilmiş rezervasyonları çakışma kontrolüne dahil etmiyoruz.
            if other_reservation.status != "active":
                continue

            # Farklı odalara ait rezervasyonları kontrol dışında bırakıyoruz.
            if other_reservation.room_number != room_number:
                continue

            # Yeni tarih aralığı başka bir aktif rezervasyonla çakışıyorsa
            # güncelleme işlemini durduruyoruz.
            if (
                check_in < other_reservation.check_out
                and check_out > other_reservation.check_in
            ):
                raise ValueError(
                    "Seçilen oda bu tarihlerde başka bir rezervasyona ayrılmış."
                )

        # Bütün kontroller başarılıysa mevcut rezervasyon bilgilerini güncelliyoruz.
        reservation.room_number = room_number
        reservation.check_in = check_in
        reservation.check_out = check_out
        reservation.guest_count = guest_count

        # Rezervasyon yeni bir odaya taşınmış olabileceği için
        # gecelik fiyatı seçilen odanın güncel fiyatına göre belirliyoruz.
        reservation.price_per_night = room.price_per_night

        # Güncellenen rezervasyon bilgilerini JSON dosyalarına kaydediyoruz.
        self.save_all()
        return reservation

    # ======================================================
    # REZERVASYON İPTAL ETME
    # ======================================================

    def cancel_reservation(self, reservation_id):

        # İptal edilmek istenen rezervasyonu numarasına göre buluyoruz.
        reservation = self.get_reservation(reservation_id)

        if reservation is None:
            raise ValueError("Rezervasyon bulunamadı.")

        # Aynı rezervasyonun ikinci kez iptal edilmesini engelliyoruz.
        if reservation.status == "cancelled":
            raise ValueError("Bu rezervasyon zaten iptal edilmiş.")

        # Rezervasyonu listeden tamamen silmek yerine durumunu iptal olarak değiştiriyoruz.
        # Böylece geçmiş rezervasyon kayıtları sistemde korunmuş olur.
        reservation.cancel()

        # İptal durumunu JSON dosyalarına kaydediyoruz.
        self.save_all()

        return reservation

    # ======================================================
    # REZERVASYONLARI LİSTELEME
    # ======================================================

    def get_reservations(self):
        # Sistemdeki tüm rezervasyon kayıtlarını döndürüyoruz.
        return self.reservations

    # ======================================================
    # MÜŞTERİLERİ LİSTELEME
    # ======================================================

    def get_customers(self):
        # Sistemde kayıtlı bütün müşteri nesnelerini döndürüyoruz.
        return self.customers
