import calendar
from datetime import date

from app.modules.module_2.plan_islemleri import PlanIslemleri
from app.modules.module_2.repository import SulamaPlaniDeposu


# Su tüketimi hesaplarını, parsel geçmişini ve aylık raporu üreten servis sınıfı
class SulamaRaporServisi:
    # Planların tutulduğu depoyu dışarıdan alır
    def __init__(self, depo):
        if not isinstance(depo, SulamaPlaniDeposu):
            raise TypeError("depo bir SulamaPlaniDeposu olmalıdır")
        self._depo = depo

    # Verilen sulama türünün toplam su tüketimini hesaplar, varsayılan olarak yalnızca tamamlananlar sayılır
    def ture_gore_su_tuketimi(self, sulama_sinifi, sadece_tamamlananlar=True):
        planlar = self._depo.ture_gore_filtrele(sulama_sinifi)
        if sadece_tamamlananlar:
            planlar = [plan for plan in planlar if plan.durum == "tamamlandi"]
        return self.planlarin_tuketimi(planlar)

    # Her sulama türü için toplam su tüketimini tür adıyla sözlük olarak döndürür
    def tum_turlerin_su_tuketimi(self, sadece_tamamlananlar=True):
        return {
            tur: self.ture_gore_su_tuketimi(sinif, sadece_tamamlananlar)
            for tur, sinif in PlanIslemleri.TUR_SINIFLARI.items()
        }

    # Bir parselin tüm sulama planlarını tarih sırasına göre listeler
    def parsel_gecmisi(self, tarla_kimligi):
        planlar = self._depo.tarlaya_gore_filtrele(tarla_kimligi)
        return sorted(planlar, key=lambda plan: (plan.sulama_tarihi, str(plan.plan_kimligi)))

    # Verilen ayın tamamlanan sulamalarından tüketim raporu üretir
    def aylik_su_tuketim_raporu(self, yil, ay):
        baslangic, bitis = self.ay_araligi(yil, ay)
        aydaki_planlar = self._depo.tarih_araligina_gore_filtrele(baslangic, bitis)
        tamamlananlar = [plan for plan in aydaki_planlar if plan.durum == "tamamlandi"]
        atlananlar = [plan for plan in aydaki_planlar if plan.durum == "atlandi"]
        tarla_bazinda = {}
        for plan in tamamlananlar:
            onceki = tarla_bazinda.get(plan.tarla_kimligi, 0)
            tarla_bazinda[plan.tarla_kimligi] = onceki + plan.su_tuketimini_hesapla()
        tur_bazinda = {}
        for tur, sinif in PlanIslemleri.TUR_SINIFLARI.items():
            tur_bazinda[tur] = self.planlarin_tuketimi([plan for plan in tamamlananlar if isinstance(plan, sinif)])
        return {
            "yil": yil,
            "ay": ay,
            "toplam_tuketim": self.planlarin_tuketimi(tamamlananlar),
            "tamamlanan_sayisi": len(tamamlananlar),
            "atlanan_sayisi": len(atlananlar),
            "tur_bazinda": tur_bazinda,
            "tarla_bazinda": tarla_bazinda,
        }

    @staticmethod
    # Verilen planların su tüketimlerini kendi türlerinin formülüyle hesaplayıp toplar
    def planlarin_tuketimi(planlar):
        return sum(plan.su_tuketimini_hesapla() for plan in planlar)

    @staticmethod
    # Yıl ve ayın ilk ve son gününü döndürür
    def ay_araligi(yil, ay):
        if isinstance(yil, bool) or not isinstance(yil, int):
            raise TypeError("yil tam sayı olmalıdır")
        if isinstance(ay, bool) or not isinstance(ay, int):
            raise TypeError("ay tam sayı olmalıdır")
        if not 1 <= ay <= 12:
            raise ValueError("ay 1 ile 12 arasında olmalıdır")
        son_gun = calendar.monthrange(yil, ay)[1]
        return date(yil, ay, 1), date(yil, ay, son_gun)