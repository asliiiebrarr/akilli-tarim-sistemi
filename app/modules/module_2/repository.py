from datetime import date

from app.modules.module_2.base import SulamaPlaniTaban
from app.modules.module_2.hatalar import SulamaHatasi


# Aranan kimlikte plan bulunamadığında fırlatılır
class PlanBulunamadiHatasi(SulamaHatasi):
    # Aranan kimliği saklar ve anlaşılır bir mesaj üretir
    def __init__(self, plan_kimligi):
        self.plan_kimligi = plan_kimligi
        super().__init__(f"Plan bulunamadı: {plan_kimligi}")


# Aynı kimlikle ikinci bir plan eklenmeye çalışıldığında fırlatılır
class MukerrerPlanHatasi(SulamaHatasi):
    # Çakışan kimliği saklar ve anlaşılır bir mesaj üretir
    def __init__(self, plan_kimligi):
        self.plan_kimligi = plan_kimligi
        super().__init__(f"Bu kimlikle zaten bir plan var: {plan_kimligi}")


# Sulama planlarını bellekte kimliğe göre saklayan ve filtreleyen depo
class SulamaPlaniDeposu:
    # Dışarıdan verilen planlarla depoyu doldurur
    def __init__(self, planlar=None):
        self._planlar = {}
        for plan in planlar or []:
            self.ekle(plan)

    # Depodaki plan sayısını döndürür
    def __len__(self):
        return len(self._planlar)

    # Planı kimliğiyle ekler, aynı kimlik varsa reddeder
    def ekle(self, plan):
        if not isinstance(plan, SulamaPlaniTaban):
            raise TypeError("Depoya yalnızca sulama planı eklenebilir")
        if plan.plan_kimligi in self._planlar:
            raise MukerrerPlanHatasi(plan.plan_kimligi)
        self._planlar[plan.plan_kimligi] = plan

    # Kimliği verilen planı siler ve silinen planı döndürür
    def sil(self, plan_kimligi):
        if plan_kimligi not in self._planlar:
            raise PlanBulunamadiHatasi(plan_kimligi)
        return self._planlar.pop(plan_kimligi)

    # Kimliğe göre planı bulur, yoksa hata verir
    def kimlige_gore_bul(self, plan_kimligi):
        if plan_kimligi not in self._planlar:
            raise PlanBulunamadiHatasi(plan_kimligi)
        return self._planlar[plan_kimligi]

    # Tüm planları yeni bir liste olarak döndürür
    def tumunu_listele(self):
        return list(self._planlar.values())

    # Belirtilen tarlaya ait planları döndürür
    def tarlaya_gore_filtrele(self, tarla_kimligi):
        return [plan for plan in self._planlar.values() if plan.tarla_kimligi == tarla_kimligi]

    # Başlangıç ve bitiş dahil olacak şekilde tarih aralığındaki planları döndürür
    def tarih_araligina_gore_filtrele(self, baslangic, bitis):
        self._tarihi_dogrula(baslangic, "Başlangıç")
        self._tarihi_dogrula(bitis, "Bitiş")
        if baslangic > bitis:
            raise ValueError("Başlangıç tarihi bitiş tarihinden sonra olamaz")
        return [plan for plan in self._planlar.values() if baslangic <= plan.sulama_tarihi <= bitis]

    # Belirtilen durumdaki planları döndürür
    def duruma_gore_filtrele(self, durum):
        if durum not in SulamaPlaniTaban.GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz durum: {durum}")
        return [plan for plan in self._planlar.values() if plan.durum == durum]

    # Verilen sulama sınıfından (ya da alt sınıflarından) olan planları döndürür
    def ture_gore_filtrele(self, sulama_sinifi):
        if not (isinstance(sulama_sinifi, type) and issubclass(sulama_sinifi, SulamaPlaniTaban)):
            raise TypeError("sulama_sinifi bir sulama planı sınıfı olmalıdır")
        return [plan for plan in self._planlar.values() if isinstance(plan, sulama_sinifi)]

    @staticmethod
    # Verilen değerin tarih nesnesi olduğunu doğrular
    def _tarihi_dogrula(deger, ad):
        if not isinstance(deger, date):
            raise TypeError(f"{ad} tarihi bir tarih nesnesi olmalıdır")