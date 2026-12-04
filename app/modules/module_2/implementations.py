from app.modules.module_2.base import SulamaPlaniTaban


# Damla sulama planı: su damlatıcılarla doğrudan köke verilir
class DamlaSulama(SulamaPlaniTaban):
    VERIM_ORANI = 0.90
    DAMLATICI_DEBISI = 2

    # Temel plan bilgilerine damlatıcı sayısını ekler
    def __init__(self, plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, damlatici_sayisi, durum="planlandi"):
        super().__init__(plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, durum)
        self.damlatici_sayisi = damlatici_sayisi

    @property
    # Parseldeki damlatıcı sayısını döndürür
    def damlatici_sayisi(self):
        return self._damlatici_sayisi

    @damlatici_sayisi.setter
    # Damlatıcı sayısı sıfırdan büyük bir tam sayı olmalıdır
    def damlatici_sayisi(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, int):
            raise TypeError("damlatici_sayisi tam sayı olmalıdır")
        if deger <= 0:
            raise ValueError("damlatici_sayisi sıfırdan büyük olmalıdır")
        self._damlatici_sayisi = deger

    # Verim yüksek olduğu için kayıp azdır, tüketim planlanan miktara yakındır
    def su_tuketimini_hesapla(self):
        return self.su_litreleri / self.VERIM_ORANI

    # Süre toplam damlatıcı debisine göre hesaplanır
    def sure_dakika_hesapla(self):
        saat = self.su_litreleri / (self.damlatici_sayisi * self.DAMLATICI_DEBISI)
        return max(1, round(saat * 60))

    # Üst sınıf özetine damlatıcı bilgisini ekler
    def ozet_olustur(self):
        return super().ozet_olustur() + f" | damlatıcı: {self.damlatici_sayisi}"


# Yağmurlama sulama planı: su havaya püskürtülerek yayılır
class YagmurlamaSulama(SulamaPlaniTaban):
    BASLANGIC_VERIMI = 0.85
    YARICAP_BASINA_KAYIP = 0.005
    EN_DUSUK_VERIM = 0.50
    YARICAP_BASINA_DEBI = 5

    # Temel plan bilgilerine yağmurlama yarıçapını ekler
    def __init__(self, plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, yagmurlama_yaricapi, durum="planlandi"):
        super().__init__(plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, durum)
        self.yagmurlama_yaricapi = yagmurlama_yaricapi

    @property
    # Yağmurlama başlığının metre cinsinden yarıçapını döndürür
    def yagmurlama_yaricapi(self):
        return self._yagmurlama_yaricapi

    @yagmurlama_yaricapi.setter
    # Yarıçap sıfırdan büyük bir sayı olmalıdır
    def yagmurlama_yaricapi(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, (int, float)):
            raise TypeError("yagmurlama_yaricapi sayı olmalıdır")
        if deger <= 0:
            raise ValueError("yagmurlama_yaricapi sıfırdan büyük olmalıdır")
        self._yagmurlama_yaricapi = deger

    # Yarıçap büyüdükçe buharlaşma ve rüzgar kaybı artar, verim düşer
    def su_tuketimini_hesapla(self):
        verim = self.BASLANGIC_VERIMI - self.yagmurlama_yaricapi * self.YARICAP_BASINA_KAYIP
        return self.su_litreleri / max(self.EN_DUSUK_VERIM, verim)

    # Geniş yarıçaplı başlık dakikada daha çok su verir, süre kısalır
    def sure_dakika_hesapla(self):
        debi = self.yagmurlama_yaricapi * self.YARICAP_BASINA_DEBI
        return max(1, round(self.su_litreleri / debi))

    # Üst sınıf özetine yarıçap bilgisini ekler
    def ozet_olustur(self):
        return super().ozet_olustur() + f" | yarıçap: {self.yagmurlama_yaricapi} m"


# Salma sulama planı: parsel su ile doldurularak sulanır
class SalmaSulama(SulamaPlaniTaban):
    VERIM_ORANI = 0.60
    YUKSEKLIK_BASINA_DAKIKA = 6

    # Temel plan bilgilerine su yüksekliğini ekler
    def __init__(self, plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, su_yuksekligi, durum="planlandi"):
        super().__init__(plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, durum)
        self.su_yuksekligi = su_yuksekligi

    @property
    # Parselde tutulacak su yüksekliğini santimetre olarak döndürür
    def su_yuksekligi(self):
        return self._su_yuksekligi

    @su_yuksekligi.setter
    # Su yüksekliği sıfırdan büyük bir sayı olmalıdır
    def su_yuksekligi(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, (int, float)):
            raise TypeError("su_yuksekligi sayı olmalıdır")
        if deger <= 0:
            raise ValueError("su_yuksekligi sıfırdan büyük olmalıdır")
        self._su_yuksekligi = deger

    # Sızma ve akış kaybı yüksek olduğu için tüketim planlanan miktardan çok fazladır
    def su_tuketimini_hesapla(self):
        return self.su_litreleri / self.VERIM_ORANI

    # Su yüksekliği arttıkça parselin dolması daha uzun sürer
    def sure_dakika_hesapla(self):
        return max(1, round(self.su_yuksekligi * self.YUKSEKLIK_BASINA_DAKIKA))

    # Üst sınıf özetine su yüksekliği bilgisini ekler
    def ozet_olustur(self):
        return super().ozet_olustur() + f" | su yüksekliği: {self.su_yuksekligi} cm"