from datetime import date

from app.modules.module_2.hatalar import SulamaHatasi
from app.modules.module_2.raporlama import SulamaRaporServisi
from app.modules.module_2.repository import SulamaPlaniDeposu
from app.modules.module_2.servis import SulamaServisi


# Bölüm başlığını ekrana yazar
def baslik_yaz(metin):
    print(f"\n=== {metin} ===")


# Üç farklı türde plan oluşturup özetlerini yazar
def planlari_olustur(servis, depo):
    servis.plan_olustur("damla", "P1", "F1", 500, date(2026, 12, 1), 100)
    servis.plan_olustur("yagmurlama", "P2", "F2", 300, date(2026, 12, 5), 8)
    servis.plan_olustur("salma", "P3", "F1", 400, date(2026, 12, 10), 10)
    servis.plan_olustur("damla", "P4", "F2", 200, date(2026, 12, 15), 20)
    for plan in depo.tumunu_listele():
        print(plan.ozet_olustur())


# Boş parsele plan yapılamadığını gösterir
def bos_parsel_dene(servis):
    try:
        servis.plan_olustur("damla", "P5", "F3", 100, date(2026, 12, 20), 10)
    except SulamaHatasi as hata:
        print("Reddedildi:", hata)


# İki planı başlatıp bitirir, türe göre hesaplanan değerleri yazar
def simulasyonu_calistir(servis):
    for plan_kimligi in ("P1", "P2"):
        tuketim, sure = servis.sulamayi_simule_et(plan_kimligi)
        print(f"{plan_kimligi}: tüketim {tuketim:.1f} litre, süre {sure} dakika")


# Yağışlı günde planlı sulamaların atlandığını gösterir
def yagisli_gunu_dene(servis):
    atlananlar = servis.yagisli_gunu_isle(date(2026, 12, 10), 14)
    print("Yağış nedeniyle atlananlar:", [plan.plan_kimligi for plan in atlananlar])


# Kurallara aykırı durum geçişinin hata verdiğini gösterir
def hatali_gecis_dene(servis):
    try:
        servis.sulamayi_bitir("P4")
    except SulamaHatasi as hata:
        print("Reddedildi:", hata)


# Tür bazlı tüketimi, parsel geçmişini ve aylık raporu yazar
def raporlari_goster(rapor):
    print("Türe göre tüketim:", rapor.tum_turlerin_su_tuketimi())
    print("F1 geçmişi:", [(p.plan_kimligi, p.durum) for p in rapor.parsel_gecmisi("F1")])
    for anahtar, deger in rapor.aylik_su_tuketim_raporu(2026, 12).items():
        print(f"  {anahtar}: {deger}")


# Modülü uçtan uca çalıştıran demo senaryosu
def main():
    tarlalar = {"F1": "planted", "F2": "growing", "F3": "empty"}
    depo = SulamaPlaniDeposu()
    servis = SulamaServisi(depo, tarlalar.get)
    rapor = SulamaRaporServisi(depo)
    baslik_yaz("1. Planlar oluşturuluyor")
    planlari_olustur(servis, depo)
    baslik_yaz("2. Boş parsele plan denemesi")
    bos_parsel_dene(servis)
    baslik_yaz("3. Sulama simülasyonu")
    simulasyonu_calistir(servis)
    baslik_yaz("4. Yağışlı gün")
    yagisli_gunu_dene(servis)
    baslik_yaz("5. Hatalı durum geçişi")
    hatali_gecis_dene(servis)
    baslik_yaz("6. Raporlar")
    raporlari_goster(rapor)


if __name__ == "__main__":
    main()