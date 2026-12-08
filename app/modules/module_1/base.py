from abc import ABC, abstractmethod

from app.modules.module_1.exceptions import GecersizAlanHatasi, GecersizDurumGecisiHatasi

# Tüm parsel türlerinin ortak soyut taban sınıfı
class ParselTabani(ABC):
    GECERLI_DURUMLAR = ("bos", "ekili", "buyuyor", "hasada_hazir")
    GECISLER = {
        "bos": ("ekili",),
        "ekili": ("buyuyor",),
        "buyuyor": ("hasada_hazir",),
        "hasada_hazir": ("bos",),
    }

    # Parseli oluşturur, alanı ve toprağı doğrulayarak kaydeder
    def __init__(self, parsel_id, ad, alan_dekar, toprak_turu, urun_adi=None, durum="bos"):
        self._parsel_id = parsel_id
        self._ad = ad
        self.alan_dekar = alan_dekar
        self.toprak_turu = toprak_turu
        self._urun_adi = urun_adi
        if durum not in self.GECERLI_DURUMLAR:
            raise GecersizDurumGecisiHatasi(f"Geçersiz durum: {durum}")
        self._durum = durum
    @property
    def parsel_id(self):
        return self._parsel_id
    @property
    def ad(self):
        return self._ad
    @property
    def alan_dekar(self):
        return self._alan_dekar
    @alan_dekar.setter
    def alan_dekar(self, deger):
        self._alan_dekar = self.alan_dogrula(deger)
    @property
    def toprak_turu(self):
        return self._toprak_turu
    @toprak_turu.setter
    def toprak_turu(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Toprak türü boş olamaz")
        self._toprak_turu = deger.strip().lower()
    @property
    def urun_adi(self):
        return self._urun_adi
    # Parselin güncel durumunu döndürür
    @property
    def durum(self):
        return self._durum
    # Durumu yalnızca izin verilen geçişlerle günceller
    @durum.setter
    def durum(self, yeni_durum):
        if yeni_durum not in self.GECERLI_DURUMLAR:
            raise GecersizDurumGecisiHatasi(f"Geçersiz durum: {yeni_durum}")
        if yeni_durum not in self.GECISLER[self._durum]:
            raise GecersizDurumGecisiHatasi(f"{self._durum} -> {yeni_durum} geçişi yapılamaz")
        self._durum = yeni_durum



            # Boş parsele ürün ekerek durumu ekili yapar
    def ekim_yap(self, urun_adi):
        if not isinstance(urun_adi, str) or not urun_adi.strip():
            raise ValueError("Ürün adı boş olamaz")
        self.durum = "ekili"
        self._urun_adi = urun_adi.strip()

    # Parselin hasada hazır olup olmadığını söyler
    def hasada_hazir_mi(self):
        return self._durum == "hasada_hazir"

    # Hasattan sonra parseli boşaltır ve ürün adını siler
    def temizle(self):
        self.durum = "bos"
        self._urun_adi = None
    @staticmethod
    def alan_dogrula(deger):
        if not isinstance(deger, (int, float)) or deger <= 0:
            raise GecersizAlanHatasi(f"Alan sıfırdan büyük olmalı: {deger}")
        return deger
    @abstractmethod
    def buyume_suresi_gun(self):
        pass
    @abstractmethod
    def tahmini_verim_kg(self):
        pass
    @abstractmethod
    def su_ihtiyaci_litre(self):
        pass



        # Dekar cinsinden alanı hektara çevirir
    @staticmethod
    def dekar_hektar(dekar):
        return dekar / 10

    # Parselin kısa bilgi metnini verir
    def __str__(self):
        return f"{type(self).__name__}({self._ad}, {self._alan_dekar} dekar, {self._durum})"