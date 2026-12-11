from app.modules.module_3.base import HasatTemel
from app.modules.module_3.repository import HasatVeriDeposu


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
        if self.kalite == HasatTemel.GECERLI_KALITELER[0]:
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
    

    # Geçersiz durum geçişi denendiğinde fırlatılan hata
class GecersizDurumGecisiHatasi(Exception):
    pass


# Hasat iş kurallarını yöneten servis sınıfı
class HasatServisi:
    KAYDEDILDI, DEPODA, BOZULDU, SATILDI = HasatTemel.GECERLI_DURUMLAR

    IZINLI_GECISLER = {
        KAYDEDILDI: (DEPODA, BOZULDU),
        DEPODA: (BOZULDU, SATILDI),
        BOZULDU: (),
        SATILDI: (),
    }

    def __init__(self, depo):
        self._depo = depo

    # Boş bir veri deposuyla yeni servis oluşturur
    @classmethod
    def bos_servis_olustur(cls):
        return cls(HasatVeriDeposu())

    # Bir durumdan diğerine geçişin izinli olup olmadığını söyler
    @staticmethod
    def gecis_izinli_mi(mevcut_durum, yeni_durum):
        return yeni_durum in HasatServisi.IZINLI_GECISLER.get(mevcut_durum, ())

    # Yeni hasat kaydını depoya ekler ve kaydı döndürür
    def hasat_kaydi_olustur(self, hasat):
        self._depo.ekle(hasat)
        return hasat

    # Kaydı depoya alır, yani durumunu depoda yapar
    def depoya_al(self, hasat_id):
        return self._durum_degistir(hasat_id, self.DEPODA)

    # Kaydı bozuldu olarak işaretler
    def bozuldu_isaretle(self, hasat_id):
        return self._durum_degistir(hasat_id, self.BOZULDU)

    # Geçişe izin varsa kaydın durumunu değiştirir
    def _durum_degistir(self, hasat_id, yeni_durum):
        hasat = self._depo.id_ile_bul(hasat_id)
        if not self.gecis_izinli_mi(hasat.durum, yeni_durum):
            raise GecersizDurumGecisiHatasi(f"{hasat.durum} durumundan {yeni_durum} durumuna geçilemez.")
        hasat.durum = yeni_durum
        return hasat
        # Depoda bekleyen ürünlerin toplam miktarını hesaplar
    def depodaki_toplam_miktar(self, urun_adi=None):
        kayitlar = self._depo.duruma_gore_filtrele(self.DEPODA)
        if urun_adi is not None:
            kayitlar = [k for k in kayitlar if k.urun_adi.lower() == urun_adi.lower()]
        return sum(k.miktar_kg for k in kayitlar)

    # Verilen kaliteye sahip kayıtları listeler
    def kaliteye_gore_listele(self, kalite):
        if kalite not in HasatTemel.GECERLI_KALITELER:
            raise ValueError("Geçersiz kalite değeri.")
        return self._depo.kaliteye_gore_filtrele(kalite)

    # Parseldeki hasatları ürün bazında toplayan rapor üretir
    def parsele_gore_verim_raporu(self, parsel_id):
        kayitlar = [k for k in self._depo.hepsini_getir() if k.parsel_id == parsel_id]
        urun_toplamlari = {}
        for kayit in kayitlar:
            urun_toplamlari[kayit.urun_adi] = urun_toplamlari.get(kayit.urun_adi, 0) + kayit.miktar_kg
        return {
            "parsel_id": parsel_id,
            "kayit_sayisi": len(kayitlar),
            "toplam_kg": sum(urun_toplamlari.values()),
            "urunler": urun_toplamlari,
        }

    # Dönüm başına verimi kg olarak hesaplar
    @staticmethod
    def verim_hesapla(toplam_kg, alan_donum):
        if alan_donum <= 0:
            raise ValueError("Alan sıfırdan büyük olmalıdır.")
        return toplam_kg / alan_donum

    # Depodaki ürünleri raf ömrüne göre kısadan uzuna sıralar
    def raf_omru_raporu(self):
        kayitlar = self._depo.duruma_gore_filtrele(self.DEPODA)
        rapor = [(k.aciklama_olustur(), k.raf_omru_gun_hesapla()) for k in kayitlar]
        return sorted(rapor, key=lambda satir: satir[1])
    
        # Depodan belirli miktarda ürün çıkarır, fazla çıkışı reddeder
    def depodan_cikar(self, hasat_id, miktar_kg):
        hasat = self._depo.id_ile_bul(hasat_id)
        if hasat.durum != self.DEPODA:
            raise GecersizDurumGecisiHatasi("Sadece depodaki ürün çıkarılabilir.")
        if miktar_kg <= 0:
            raise ValueError("Çıkış miktarı sıfırdan büyük olmalıdır.")
        if miktar_kg > hasat.miktar_kg:
            raise ValueError("Depodaki miktardan fazla ürün çıkarılamaz.")
        if miktar_kg == hasat.miktar_kg:
            return self._durum_degistir(hasat_id, self.SATILDI)
        hasat.miktar_kg = hasat.miktar_kg - miktar_kg
        return hasat