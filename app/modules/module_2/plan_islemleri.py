from datetime import date

from app.modules.module_2.base import SulamaPlaniTaban
from app.modules.module_2.hatalar import BilinmeyenSulamaTuruHatasi, GecersizDurumGecisiHatasi
from app.modules.module_2.implementations import DamlaSulama, SalmaSulama, YagmurlamaSulama


# Plan durum geçişlerini ve plan üretme işlerini mevcut sınıfları değiştirmeden yönetir
class PlanIslemleri:
    GECERLI_GECISLER = {
        "planlandi": ("calisiyor", "atlandi"),
        "calisiyor": ("tamamlandi",),
        "tamamlandi": (),
        "atlandi": (),
    }
    TUR_SINIFLARI = {
        "damla": DamlaSulama,
        "yagmurlama": YagmurlamaSulama,
        "salma": SalmaSulama,
    }

    # Planın durumunu yalnızca izin verilen geçişlere göre değiştirir
    def durum_degistir(self, plan, yeni_durum):
        if not isinstance(plan, SulamaPlaniTaban):
            raise TypeError("plan bir sulama planı olmalıdır")
        if yeni_durum not in plan.GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz durum: {yeni_durum}")
        if yeni_durum not in self.GECERLI_GECISLER[plan.durum]:
            raise GecersizDurumGecisiHatasi(plan.durum, yeni_durum)
        plan.durum = yeni_durum

    # Planlanmış sulamayı başlatır
    def baslat(self, plan):
        self.durum_degistir(plan, "calisiyor")

    # Çalışan sulamayı tamamlandı olarak işaretler
    def tamamla(self, plan):
        self.durum_degistir(plan, "tamamlandi")

    # Başlamamış sulamayı atlandı olarak işaretler
    def atla(self, plan):
        self.durum_degistir(plan, "atlandi")

    @classmethod
    # Sözlükteki tür adına göre doğru sınıftan plan üretir, metin tarihi tarihe çevirir
    def sozlukten_plan_olustur(cls, veri):
        veri = dict(veri)
        tur = veri.pop("tur", None)
        if tur not in cls.TUR_SINIFLARI:
            raise BilinmeyenSulamaTuruHatasi(tur)
        if isinstance(veri.get("sulama_tarihi"), str):
            veri["sulama_tarihi"] = date.fromisoformat(veri["sulama_tarihi"])
        return cls.TUR_SINIFLARI[tur](**veri)

    @classmethod
    # Verilen türde planı bugünün tarihiyle üretir, türe özgü değerler sona eklenir
    def bugun_icin_plan_olustur(cls, tur, plan_kimligi, tarla_kimligi, su_litreleri, *ozel_degerler):
        if tur not in cls.TUR_SINIFLARI:
            raise BilinmeyenSulamaTuruHatasi(tur)
        return cls.TUR_SINIFLARI[tur](plan_kimligi, tarla_kimligi, su_litreleri, date.today(), *ozel_degerler)

    @staticmethod
    # Litreyi metreküpe çevirir
    def litreyi_metrekupe_cevir(litre):
        if isinstance(litre, bool) or not isinstance(litre, (int, float)):
            raise TypeError("Litre sayı olmalıdır")
        if litre < 0:
            raise ValueError("Litre negatif olamaz")
        return litre / 1000

    @staticmethod
    # Yağış miktarı eşiğe ulaşıyorsa gün yağışlı sayılır
    def yagisli_mi(yagis_mm, esik_mm=5):
        if isinstance(yagis_mm, bool) or not isinstance(yagis_mm, (int, float)):
            raise TypeError("Yağış miktarı sayı olmalıdır")
        if yagis_mm < 0:
            raise ValueError("Yağış miktarı negatif olamaz")
        return yagis_mm >= esik_mm