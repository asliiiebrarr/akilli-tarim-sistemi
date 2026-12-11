import datetime

from app.modules.module_1.exceptions import ParselBulunamadiHatasi
from app.modules.module_1.exceptions import GecersizDurumGecisiHatasi
from app.modules.module_1.implementations import ParselServisi
from app.modules.module_1.repository import ParselDeposu
from app.modules.module_2.repository import SulamaPlaniDeposu
from app.modules.module_2.servis import BosParselHatasi, SulamaServisi
from app.modules.module_3.base import HasatTemel
from app.modules.module_3.implementations import HasatServisi, TahilHasat


# Modül 2'nin parsel durumunu sorduğu fonksiyonu Modül 1 servisinden üretir
def tarla_durumu_fonksiyonu(parsel_servisi):
    def durum_getir(parsel_id):
        try:
            return "ekili" if parsel_servisi.ekili_mi(parsel_id) else "bos"
        except ParselBulunamadiHatasi:
            return None
    return durum_getir


# Modül 1, 2 ve 3 entegrasyon senaryosunu çalıştırır
def calistir():
    # Adım 1: parsel oluştur ve ürün ek (Modül 1)
    parsel_servisi = ParselServisi.listeden_kur(ParselDeposu(), [
        {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
        {"tur": "sebze", "parsel_id": 2, "ad": "Sera Yanı", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
        {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
    ])
    parsel_servisi.urun_ek(1, "Buğday")
    parsel_servisi.urun_ek(3, "Elma")
    print("1. Ekim yapıldı, toplam ekili alan:", parsel_servisi.toplam_ekili_alan(), "dekar")

    # Adım 2: ekili parsele sulama planı yapılır, boş parsele yapılamaz (Modül 2 -> Modül 1)
    sulama_servisi = SulamaServisi(
        SulamaPlaniDeposu(), tarla_durumu_fonksiyonu(parsel_servisi), bos_durum="bos"
    )
    tarih = datetime.date(2026, 12, 15)
    plan = sulama_servisi.plan_olustur("damla", 1, 1, 5000, tarih, 50)
    print("2. Sulama planı yapıldı:", plan.ozet_olustur())
    try:
        sulama_servisi.plan_olustur("damla", 2, 2, 3000, tarih, 30)
    except BosParselHatasi as hata:
        print("   Beklenen hata (boş parsel):", hata)
    tuketim, sure = sulama_servisi.sulamayi_simule_et(1)
    print("   Sulama simüle edildi: tüketim", round(tuketim), "litre,", sure, "dakika")

    # Parsel 1 hasada hazır hale gelir (Modül 1)
    parsel_servisi.durum_guncelle(1, "buyuyor")
    parsel_servisi.durum_guncelle(1, "hasada_hazir")
    hazir = parsel_servisi.hasada_hazir_parseller()[0]
    print("3. Hasada hazır parsel:", hazir.ad, "| tahmini verim:", hazir.tahmini_verim_kg(), "kg")

    # Adım 3: hasat kaydı alınır, parsel boşalır (Modül 3 -> Modül 1)
    hasat_servisi = HasatServisi.bos_servis_olustur()
    kalite = HasatTemel.GECERLI_KALITELER[-1]
    hasat = TahilHasat(1, hazir.parsel_id, hazir.urun_adi, hazir.tahmini_verim_kg(), kalite, 12)
    hasat_servisi.parselden_hasat_al(parsel_servisi, hasat)
    print("4. Hasat alındı:", hasat.aciklama_olustur())
    print("   Parsel 1 hâlâ ekili mi:", parsel_servisi.ekili_mi(1))

    # Hasada hazır olmayan parselden hasat alınamaz
    yeni_hasat = TahilHasat(2, 3, "Elma", 500, kalite, 12)
    try:
        hasat_servisi.parselden_hasat_al(parsel_servisi, yeni_hasat)
    except GecersizDurumGecisiHatasi as hata:
        print("5. Beklenen hata (hazır olmayan parsel):", hata)


if __name__ == "__main__":
    calistir()