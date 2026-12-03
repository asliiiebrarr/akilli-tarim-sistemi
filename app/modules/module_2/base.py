
from abc import ABC, abstractmethod
from datetime import date


# Tüm sulama planı türlerinin ortak soyut taban sınıfı
class SulamaPlaniTaban(ABC):

    GECERLI_DURUMLAR = ("planlandi", "calisiyor", "tamamlandi", "atlandi")

    # Plan bilgilerini alır ve doğrulayarak saklar
    def __init__(self, plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, durum="planlandi"):
        self.plan_kimligi = plan_kimligi
        self.tarla_kimligi = tarla_kimligi
        self.su_litreleri = su_litreleri
        self.sulama_tarihi = sulama_tarihi
        self.durum = durum

    @property
    # Plan kimliğini döndürür
    def plan_kimligi(self):
        return self._plan_kimligi

    @plan_kimligi.setter
    # Plan kimliği boş olamaz
    def plan_kimligi(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Plan kimliği boş olamaz")
        self._plan_kimligi = deger

    @property
    # Sulanacak tarlanın kimliğini döndürür
    def tarla_kimligi(self):
        return self._tarla_kimligi

    @tarla_kimligi.setter
    # Tarla kimliği boş olamaz
    def tarla_kimligi(self, deger):
        if deger is None or str(deger).strip() == "":
            raise ValueError("Tarla kimliği boş olamaz")
        self._tarla_kimligi = deger

    @property
    # Planlanan su miktarını litre olarak döndürür
    def su_litreleri(self):
        return self._su_litreleri

    @su_litreleri.setter
    # Su miktarı sayı olmalı ve sıfırdan büyük olmalıdır
    def su_litreleri(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, (int, float)):
            raise TypeError("Su miktarı sayı olmalıdır")
        if deger <= 0:
            raise ValueError("Su miktarı sıfırdan büyük olmalıdır")
        self._su_litreleri = deger

    @property
    # Sulama tarihini döndürür
    def sulama_tarihi(self):
        return self._sulama_tarihi

    @sulama_tarihi.setter
    # Tarih bir date nesnesi olmalıdır
    def sulama_tarihi(self, deger):
        if not isinstance(deger, date):
            raise TypeError("Sulama tarihi bir tarih nesnesi olmalıdır")
        self._sulama_tarihi = deger

    @property
    # Planın durumunu döndürür
    def durum(self):
        return self._durum

    @durum.setter
    # Durum yalnızca geçerli değerlerden biri olabilir
    def durum(self, deger):
        if deger not in self.GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz durum: {deger}")
        self._durum = deger

    @abstractmethod
    # Sulama türüne göre gerçek su tüketimini litre olarak hesaplar
    def su_tuketimini_hesapla(self):
        pass

    @abstractmethod
    # Sulama türüne göre tahmini süreyi dakika olarak verir
    def sure_dakika_hesapla(self):
        pass

    # Planı özetleyen tek satırlık metin üretir
    def ozet_olustur(self):
        return (
            f"{self.__class__.__name__} #{self.plan_kimligi} | tarla: {self.tarla_kimligi} | "
            f"tüketim: {self.su_tuketimini_hesapla():.1f} litre | "
            f"süre: {self.sure_dakika_hesapla()} dakika | durum: {self.durum}"
        )
