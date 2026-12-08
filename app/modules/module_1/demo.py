from app.modules.module_1.implementations import ParselServisi
from app.modules.module_1.repository import ParselDeposu
from app.modules.module_1.exceptions import GecersizAlanHatasi, GecersizDurumGecisiHatasi


# Modül 1 için çalışır demo senaryosu
def calistir():
    veriler = [
        {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
        {"tur": "sebze", "parsel_id": 2, "ad": "Sera Yanı", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
        {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
    ]
    servis = ParselServisi.listeden_kur(ParselDeposu(), veriler)
    print("Parseller kuruldu:", len(servis._depo))
    servis.urun_ek(1, "Buğday")
    servis.urun_ek(2, "Domates")
    print("Ekili alan:", servis.toplam_ekili_alan(), "dekar")
    print("Toplam su ihtiyacı:", servis.toplam_su_ihtiyaci(), "litre")
    for parsel in servis._depo.tumunu_getir():
        print(parsel, "| verim:", parsel.tahmini_verim_kg(), "kg")
    servis.durum_guncelle(1, "buyuyor")
    servis.durum_guncelle(1, "hasada_hazir")
    print("Hasada hazır:", [p.ad for p in servis.hasada_hazir_parseller()])
    servis.parseli_bosalt(1)
    print("Boşaltıldı, ekili alan:", servis.toplam_ekili_alan())
    try:
        servis.parsel_ekle(servis._depo.bul(1).__class__(9, "Hatalı", -4, "Kil", "Arpa"))
    except GecersizAlanHatasi as hata:
        print("Hata yakalandı:", hata)
    try:
        servis.parseli_bosalt(2)
    except GecersizDurumGecisiHatasi as hata:
        print("Hata yakalandı:", hata)


if __name__ == "__main__":
    calistir()