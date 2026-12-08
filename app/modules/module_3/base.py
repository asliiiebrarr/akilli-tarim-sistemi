from abc import ABC, abstractmethod

# Hasat kayıtlarının soyut temel sınıfı
class HasatTemel(ABC):
    GECERLI_KALITELER = ("düşük", "orta", "yüksek")
    GECERLI_DURUMLAR = ("kaydedildi", "depolandı", "bozuldu", "satıldı")

    def __init__(self, hasat_id, parsel_id, urun_adi, miktar_kg, kalite, durum="kaydedildi"):
        self._hasat_id = hasat_id
        self._parsel_id = parsel_id
        self.urun_adi = urun_adi
        self.miktar_kg = miktar_kg
        self.kalite = kalite
        self.durum = durum

    @property
    def miktar_kg(self):
        return self._miktar_kg

    @miktar_kg.setter
    def miktar_kg(self, deger):
        if deger <= 0:
            raise ValueError("Miktar sıfırdan büyük olmalıdır.")
        self._miktar_kg = deger
    @property
    def urun_adi (self):
        return self._urun_adi
    @urun_adi.setter
    def urun_adi(self,deger):
        if not deger or not deger.strip():
            raise ValueError("Ürün adı boş olamaz")
        self._urun_adi = deger
    @property
    def kalite(self):
        return self._kalite
    @kalite.setter
    def kalite(self,deger):
        if deger not in self.GECERLI_KALITELER:
            raise ValueError("Gecersiz kalite: düşük,orta veya yüksek olmalı")
        self._kalite = deger
    @property
    def durum(self):
        return self._durum
    @durum.setter
    def durum(self,deger):
        if deger not in self.GECERLI_DURUMLAR:
            raise ValueError("Gecersiz durum :kaydedildi, depolandı, bozuldu ya da satıldı olmalı ")   
        self._durum =  deger
    @property
    def hasat_id(self):
        return self._hasat_id
    @property
    def parsel_id(self):
        return self._parsel_id
    @abstractmethod
    def raf_omru_gun_hesapla(self):
        pass

    @abstractmethod
    def aciklama_olustur(self):
        pass
