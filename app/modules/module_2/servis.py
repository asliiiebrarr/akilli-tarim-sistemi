from app.modules.module_2.hatalar import BilinmeyenSulamaTuruHatasi, SulamaHatasi
from app.modules.module_2.plan_islemleri import PlanIslemleri
from app.modules.module_2.repository import SulamaPlaniDeposu


# Boş ya da kayıtlı olmayan parsele plan yapılmak istendiğinde fırlatılır
class BosParselHatasi(SulamaHatasi):
    # Parsel kimliğini saklar ve anlaşılır bir mesaj üretir
    def __init__(self, tarla_kimligi):
        self.tarla_kimligi = tarla_kimligi
        super().__init__(f"Boş ya da kayıtsız parsele sulama planı yapılamaz: {tarla_kimligi}")


# Sulama modülünün iş kurallarını yöneten servis sınıfı
class SulamaServisi:
    # Depoyu, parsel durumu sorgulayan fonksiyonu ve boş parsel durumunu dışarıdan alır
    def __init__(self, depo, tarla_durumu_getir, bos_durum="empty", islemler=None):
        if not isinstance(depo, SulamaPlaniDeposu):
            raise TypeError("depo bir SulamaPlaniDeposu olmalıdır")
        if not callable(tarla_durumu_getir):
            raise TypeError("tarla_durumu_getir çağrılabilir olmalıdır")
        self._depo = depo
        self._tarla_durumu_getir = tarla_durumu_getir
        self._bos_durum = bos_durum
        self._islemler = islemler or PlanIslemleri()

    # Parsel boş değilse seçilen türde plan üretir ve depoya ekler
    def plan_olustur(self, tur, plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, *ozel_degerler):
        if tur not in PlanIslemleri.TUR_SINIFLARI:
            raise BilinmeyenSulamaTuruHatasi(tur)
        tarla_durumu = self._tarla_durumu_getir(tarla_kimligi)
        if tarla_durumu is None or tarla_durumu == self._bos_durum:
            raise BosParselHatasi(tarla_kimligi)
        sinif = PlanIslemleri.TUR_SINIFLARI[tur]
        plan = sinif(plan_kimligi, tarla_kimligi, su_litreleri, sulama_tarihi, *ozel_degerler)
        self._depo.ekle(plan)
        return plan

    # Planlanmış sulamayı başlatır
    def sulamayi_baslat(self, plan_kimligi):
        plan = self._depo.kimlige_gore_bul(plan_kimligi)
        self._islemler.baslat(plan)
        return plan

    # Çalışan sulamayı bitirir
    def sulamayi_bitir(self, plan_kimligi):
        plan = self._depo.kimlige_gore_bul(plan_kimligi)
        self._islemler.tamamla(plan)
        return plan

    # Başlamamış sulamayı atlar
    def sulamayi_atla(self, plan_kimligi):
        plan = self._depo.kimlige_gore_bul(plan_kimligi)
        self._islemler.atla(plan)
        return plan

    # Sulamayı başlatıp bitirir, türe göre hesaplanan tüketim ve süreyi döndürür
    def sulamayi_simule_et(self, plan_kimligi):
        plan = self.sulamayi_baslat(plan_kimligi)
        tuketim = plan.su_tuketimini_hesapla()
        sure = plan.sure_dakika_hesapla()
        self.sulamayi_bitir(plan_kimligi)
        return tuketim, sure

    # Gün yağışlıysa tek bir planı atlar, atlandıysa True döndürür
    def yagisli_gunde_atla(self, plan_kimligi, yagis_mm, esik_mm=5):
        if not PlanIslemleri.yagisli_mi(yagis_mm, esik_mm):
            return False
        self.sulamayi_atla(plan_kimligi)
        return True

    # Gün yağışlıysa o tarihteki henüz başlamamış tüm planları atlar
    def yagisli_gunu_isle(self, tarih, yagis_mm, esik_mm=5):
        if not PlanIslemleri.yagisli_mi(yagis_mm, esik_mm):
            return []
        atlananlar = []
        for plan in self._depo.tarih_araligina_gore_filtrele(tarih, tarih):
            if plan.durum == "planlandi":
                self._islemler.atla(plan)
                atlananlar.append(plan)
        return atlananlar