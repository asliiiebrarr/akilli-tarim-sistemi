from app.modules.module_1.base import ParselTabani


# Tahıl ekilen parsel türü
class TahilParseli(ParselTabani):
    VERIM_KG_DEKAR = 400
    BUYUME_GUN = 180
    SU_LITRE_DEKAR = 250000

    # Tahıl parselini oluşturur ve tahıl türünü doğrulayarak kaydeder
    def __init__(self, parsel_id, ad, alan_dekar, toprak_turu, tahil_turu, urun_adi=None, durum="bos"):
        super().__init__(parsel_id, ad, alan_dekar, toprak_turu, urun_adi, durum)
        self.tahil_turu = tahil_turu

    # Tahıl türünü döndürür
    @property
    def tahil_turu(self):
        return self._tahil_turu

    # Tahıl türünün boş olmamasını sağlar
    @tahil_turu.setter
    def tahil_turu(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Tahıl türü boş olamaz")
        self._tahil_turu = deger.strip().lower()

    # Tahılın büyüme süresini verir
    def buyume_suresi_gun(self):
        return self.BUYUME_GUN

    # Alana göre tahmini tahıl verimini hesaplar
    def tahmini_verim_kg(self):
        return self.alan_dekar * self.VERIM_KG_DEKAR

    # Alana göre gerekli su miktarını hesaplar
    def su_ihtiyaci_litre(self):
        return self.alan_dekar * self.SU_LITRE_DEKAR


# Sebze ekilen parsel türü
class SebzeParseli(ParselTabani):
    VERIM_KG_DEKAR = 3000
    BUYUME_GUN = 90
    SULAMA_LITRE_DEKAR = 20000

    # Sebze parselini oluşturur ve sulama sıklığını doğrulayarak kaydeder
    def __init__(self, parsel_id, ad, alan_dekar, toprak_turu, sulama_sikligi_gun, urun_adi=None, durum="bos"):
        super().__init__(parsel_id, ad, alan_dekar, toprak_turu, urun_adi, durum)
        self.sulama_sikligi_gun = sulama_sikligi_gun

    # Kaç günde bir sulandığını döndürür
    @property
    def sulama_sikligi_gun(self):
        return self._sulama_sikligi_gun

    # Sulama sıklığının pozitif tam sayı olmasını sağlar
    @sulama_sikligi_gun.setter
    def sulama_sikligi_gun(self, deger):
        if not isinstance(deger, int) or deger <= 0:
            raise ValueError("Sulama sıklığı pozitif tam sayı olmalı")
        self._sulama_sikligi_gun = deger

    # Sebzenin büyüme süresini verir
    def buyume_suresi_gun(self):
        return self.BUYUME_GUN

    # Alana göre tahmini sebze verimini hesaplar
    def tahmini_verim_kg(self):
        return self.alan_dekar * self.VERIM_KG_DEKAR

    # Sulama sıklığına göre toplam su ihtiyacını hesaplar
    def su_ihtiyaci_litre(self):
        sulama_sayisi = self.BUYUME_GUN // self.sulama_sikligi_gun
        return sulama_sayisi * self.alan_dekar * self.SULAMA_LITRE_DEKAR


# Meyve ağacı dikili parsel türü
class MeyveBahcesiParseli(ParselTabani):
    VERIM_KG_AGAC = 40
    BUYUME_GUN = 365
    SU_LITRE_AGAC = 15000

    # Bahçeyi oluşturur ve ağaç sayısını doğrulayarak kaydeder
    def __init__(self, parsel_id, ad, alan_dekar, toprak_turu, agac_sayisi, urun_adi=None, durum="bos"):
        super().__init__(parsel_id, ad, alan_dekar, toprak_turu, urun_adi, durum)
        self.agac_sayisi = agac_sayisi

    # Ağaç sayısını döndürür
    @property
    def agac_sayisi(self):
        return self._agac_sayisi

    # Ağaç sayısının pozitif tam sayı olmasını sağlar
    @agac_sayisi.setter
    def agac_sayisi(self, deger):
        if not isinstance(deger, int) or deger <= 0:
            raise ValueError("Ağaç sayısı pozitif tam sayı olmalı")
        self._agac_sayisi = deger

    # Meyve ağacının yıllık döngü süresini verir
    def buyume_suresi_gun(self):
        return self.BUYUME_GUN

    # Ağaç sayısına göre tahmini meyve verimini hesaplar
    def tahmini_verim_kg(self):
        return self.agac_sayisi * self.VERIM_KG_AGAC

    # Ağaç sayısına göre gerekli su miktarını hesaplar
    def su_ihtiyaci_litre(self):
        return self.agac_sayisi * self.SU_LITRE_AGAC


# Parsel iş kurallarını yöneten servis sınıfı
class ParselServisi:
    TURLER = {
        "tahil": TahilParseli,
        "sebze": SebzeParseli,
        "meyve": MeyveBahcesiParseli,
    }

    # Servisi, verilen depoyla çalışacak şekilde oluşturur
    def __init__(self, depo):
        self._depo = depo

    # Yeni parseli depoya ekler ve geri döndürür
    def parsel_ekle(self, parsel):
        self._depo.ekle(parsel)
        return parsel

    # Kimliği verilen parsele ürün eker
    def urun_ek(self, parsel_id, urun_adi):
        parsel = self._depo.bul(parsel_id)
        parsel.ekim_yap(urun_adi)
        return parsel

    # Parselin durumunu izin verilen geçişlerle günceller
    def durum_guncelle(self, parsel_id, yeni_durum):
        parsel = self._depo.bul(parsel_id)
        parsel.durum = yeni_durum
        return parsel

    # Verilen ürünün ekili olduğu parselleri listeler
    def urune_gore_listele(self, urun_adi):
        aranan = urun_adi.strip().lower()
        return [p for p in self._depo.tumunu_getir() if p.urun_adi and p.urun_adi.lower() == aranan]

    # Boş olmayan parsellerin toplam alanını dekar olarak verir
    def toplam_ekili_alan(self):
        return sum(p.alan_dekar for p in self._depo.tumunu_getir() if p.durum != "bos")

    # Hasada hazır parselleri listeler
    def hasada_hazir_parseller(self):
        return [p for p in self._depo.tumunu_getir() if p.hasada_hazir_mi()]

    # Parselin ekili olup olmadığını söyler (Modül 2 kullanır)
    def ekili_mi(self, parsel_id):
        return self._depo.bul(parsel_id).durum != "bos"

    # Hasattan sonra parseli boşaltır (Modül 3 kullanır)
    def parseli_bosalt(self, parsel_id):
        parsel = self._depo.bul(parsel_id)
        parsel.temizle()
        return parsel

    # Tüm parsellerin toplam su ihtiyacını türünü bilmeden hesaplar
    def toplam_su_ihtiyaci(self):
        return sum(p.su_ihtiyaci_litre() for p in self._depo.tumunu_getir())

    # Sözlük verisinden uygun türde parsel üretir
    @classmethod
    def sozlukten_parsel(cls, veri):
        tur = veri.get("tur")
        if tur not in cls.TURLER:
            raise ValueError(f"Bilinmeyen parsel türü: {tur}")
        ortak = (veri["parsel_id"], veri["ad"], veri["alan_dekar"], veri["toprak_turu"])
        return cls.TURLER[tur](*ortak, veri["ozel_deger"])

    # Sözlük listesinden parselleri üretip depoya ekleyen servis kurar
    @classmethod
    def listeden_kur(cls, depo, veri_listesi):
        servis = cls(depo)
        for veri in veri_listesi:
            servis.parsel_ekle(cls.sozlukten_parsel(veri))
        return servis