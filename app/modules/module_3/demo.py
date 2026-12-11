from app.modules.module_3.implementations import (
    TahilHasat, SebzeHasat, MeyveHasat, HasatServisi, GecersizDurumGecisiHatasi,
)

# Demoda kullanılacak örnek veriler sınıfların dışında tanımlanır
HASAT_VERILERI = [
    (TahilHasat, (1, 1, "buğday", 500, "yüksek", 12)),
    (SebzeHasat, (2, 2, "domates", 200, "orta", 10)),
    (SebzeHasat, (3, 2, "biber", 100, "düşük", 8)),
    (MeyveHasat, (4, 3, "elma", 300, "orta", "buyuk")),
]


# Modülün çalışan örnek senaryosu
def calistir():
    servis = HasatServisi.bos_servis_olustur()
    for sinif, degerler in HASAT_VERILERI:
        kayit = servis.hasat_kaydi_olustur(sinif(*degerler))
        print("Kaydedildi:", kayit.aciklama_olustur())

    for numara in (1, 2, 4):
        servis.depoya_al(numara)
    servis.bozuldu_isaretle(3)
    print("Depodaki toplam kg:", servis.depodaki_toplam_miktar())

    print("Raf ömrü raporu:")
    for aciklama, gun in servis.raf_omru_raporu():
        print(" ", aciklama, "->", gun, "gün")

    rapor = servis.parsele_gore_verim_raporu(2)
    print("Parsel 2 raporu:", rapor)
    print("Dönüm başına verim:", HasatServisi.verim_hesapla(rapor["toplam_kg"], 10))

    servis.depodan_cikar(1, 200)
    print("Çıkıştan sonra depo:", servis.depodaki_toplam_miktar())

    try:
        servis.depodan_cikar(1, 9999)
    except ValueError as hata:
        print("Beklenen hata:", hata)

    try:
        servis.depoya_al(3)
    except GecersizDurumGecisiHatasi as hata:
        print("Beklenen hata:", hata)


if __name__ == "__main__":
    calistir()