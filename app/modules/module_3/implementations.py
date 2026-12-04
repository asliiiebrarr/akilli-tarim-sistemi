from app.modules.module_3.base import HasatTemel


# Tahıl hasatlarını temsil eden sınıf
class TahilHasat(HasatTemel):
    def __init__(self, hasat_id, parsel_id, urun_adi, miktar_kg, kalite, nem_orani, durum="kaydedildi"):
        super().__init__(hasat_id, parsel_id, urun_adi, miktar_kg, kalite, durum)
        self.nem_orani = nem_orani

    @property
    def nem_orani(self):
        return self._nem_orani

    @nem_orani.setter
    def nem_orani(self, deger):
        if deger < 0 or deger > 100:
            raise ValueError("Nem oranı 0 ile 100 arasında olmalıdır.")
        self._nem_orani = deger

    # Nem düşükse tahıl uzun süre saklanabilir
    def raf_omru_gun_hesapla(self):
        if self.nem_orani <= 14:
            return 365
        return 90

    # Tahılın özet bilgisini metin olarak döndürür
    def aciklama_olustur(self):
        return f"Tahıl: {self.urun_adi}, {self.miktar_kg} kg, nem %{self.nem_orani}"


# Sebze hasatlarını temsil eden sınıf
class SebzeHasat(HasatTemel):
    def __init__(self, hasat_id, parsel_id, urun_adi, miktar_kg, kalite, raf_omru_gun, durum="kaydedildi"):
        super().__init__(hasat_id, parsel_id, urun_adi, miktar_kg, kalite, durum)
        self.raf_omru_gun = raf_omru_gun

    @property
    def raf_omru_gun(self):
        return self._raf_omru_gun

    @raf_omru_gun.setter
    def raf_omru_gun(self, deger):
        if deger <= 0:
            raise ValueError("Raf ömrü sıfırdan büyük olmalıdır.")
        self._raf_omru_gun = deger

    # Kalitesi düşük sebzenin raf ömrü yarıya iner
    def raf_omru_gun_hesapla(self):
        if self.kalite == "dusuk":
            return self.raf_omru_gun // 2
        return self.raf_omru_gun

    # Sebzenin özet bilgisini metin olarak döndürür
    def aciklama_olustur(self):
        return f"Sebze: {self.urun_adi}, {self.miktar_kg} kg, raf ömrü {self.raf_omru_gun} gün"


# Meyve hasatlarını temsil eden sınıf
class MeyveHasat(HasatTemel):
    GECERLI_KALIBRELER = ("kucuk", "orta", "buyuk")
    RAF_OMRU = {"kucuk": 20, "orta": 30, "buyuk": 40}

    def __init__(self, hasat_id, parsel_id, urun_adi, miktar_kg, kalite, kalibre, durum="kaydedildi"):
        super().__init__(hasat_id, parsel_id, urun_adi, miktar_kg, kalite, durum)
        self.kalibre = kalibre

    @property
    def kalibre(self):
        return self._kalibre

    @kalibre.setter
    def kalibre(self, deger):
        if deger not in self.GECERLI_KALIBRELER:
            raise ValueError("Kalibre kucuk, orta veya buyuk olmalıdır.")
        self._kalibre = deger

    # Büyük kalibreli meyve daha uzun saklanır
    def raf_omru_gun_hesapla(self):
        return self.RAF_OMRU[self.kalibre]

    # Meyvenin özet bilgisini metin olarak döndürür
    def aciklama_olustur(self):
        return f"Meyve: {self.urun_adi}, {self.miktar_kg} kg, kalibre {self.kalibre}"