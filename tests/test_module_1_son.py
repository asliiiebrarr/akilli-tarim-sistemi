import unittest

from app.modules.module_1.exceptions import GecersizDurumGecisiHatasi, ParselBulunamadiHatasi
from app.modules.module_1.implementations import ParselServisi
from app.modules.module_1.rapor import ParselRaporu
from app.modules.module_1.repository import ParselDeposu


# Dört türlü parselle yapılan son kontrol testleri
class SonKontrolTesti(unittest.TestCase):
    # Her testte dört parselli servis kurulur
    def setUp(self):
        veriler = [
            {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
            {"tur": "sebze", "parsel_id": 2, "ad": "Sera Yanı", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
            {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
            {"tur": "sera", "parsel_id": 4, "ad": "Sera", "alan_dekar": 2, "toprak_turu": "Tın", "ozel_deger": 25},
        ]
        self.servis = ParselServisi.listeden_kur(ParselDeposu(), veriler)

    # Tür adları sırayla gelir
    def test_tur_adlari(self):
        turler = [p.sozluge_cevir()["tur"] for p in self.servis._depo.tumunu_getir()]
        self.assertEqual(turler, ["tahil", "sebze", "meyve", "sera"])

    # Tahıl özel değeri tahıl türüdür
    def test_tahil_ozel_deger(self):
        self.assertEqual(self.servis._depo.bul(1).ozel_deger(), "buğday")

    # Sebze özel değeri sulama sıklığıdır
    def test_sebze_ozel_deger(self):
        self.assertEqual(self.servis._depo.bul(2).ozel_deger(), 3)

    # Meyve özel değeri ağaç sayısıdır
    def test_meyve_ozel_deger(self):
        self.assertEqual(self.servis._depo.bul(3).ozel_deger(), 100)

    # Sera özel değeri sıcaklıktır
    def test_sera_ozel_deger(self):
        self.assertEqual(self.servis._depo.bul(4).ozel_deger(), 25)

    # Sera verimi alana göre hesaplanır
    def test_sera_verim(self):
        self.assertEqual(self.servis._depo.bul(4).tahmini_verim_kg(), 16000)

    # Serin serada su artışı yoktur
    def test_sera_su(self):
        self.assertEqual(self.servis._depo.bul(4).su_ihtiyaci_litre(), 80000)

    # Toplam verim dört parselin toplamıdır
    def test_toplam_verim(self):
        self.assertEqual(self.servis.toplam_verim(), 39000)

    # En büyük parsel Kuzey'dir
    def test_en_buyuk_kimlik(self):
        self.assertEqual(self.servis.en_buyuk_parsel().parsel_id, 1)

    # Alana göre büyükten küçüğe sıralama
    def test_buyukten_kucuge(self):
        self.assertEqual([p.parsel_id for p in self.servis.alana_gore_sirala()], [1, 3, 2, 4])

    # sorted küçükten büyüğe sıralar
    def test_kucukten_buyuge(self):
        self.assertEqual([p.parsel_id for p in sorted(self.servis._depo.tumunu_getir())], [4, 2, 3, 1])

    # Tür özetinin toplamı parsel sayısıdır
    def test_tur_ozeti_toplami(self):
        self.assertEqual(sum(self.servis.tur_ozeti().values()), 4)

    # Durum sayılarının toplamı parsel sayısıdır
    def test_durum_sayilari_toplami(self):
        self.assertEqual(sum(self.servis.durum_sayilari().values()), 4)

    # Tın toprağının toplam alanı
    def test_tin_alani(self):
        self.assertEqual(self.servis.toprak_turune_gore_alan("tın"), 7)

    # Sera ekilince ekili alan artar
    def test_sera_ekimi(self):
        self.servis.urun_ek(4, "Domates")
        self.assertEqual(self.servis.toplam_ekili_alan(), 2)

    # Boşaltma zinciri ürün adını siler
    def test_bosaltma_zinciri(self):
        self.servis.urun_ek(3, "Elma")
        self.servis.durum_guncelle(3, "buyuyor")
        self.servis.durum_guncelle(3, "hasada_hazir")
        self.servis.parseli_bosalt(3)
        self.assertIsNone(self.servis._depo.bul(3).urun_adi)

    # Silinen parselin verimi toplamdan düşer
    def test_silinen_parsel_verimi(self):
        self.servis.parsel_sil(1)
        self.assertEqual(self.servis.toplam_verim(), 35000)

    # Rapor toplam alanı hektar verir
    def test_rapor_hektar(self):
        self.assertAlmostEqual(ParselRaporu(self.servis).toplam_alan_hektar(), 2.5)

    # Rapora göre en çok su isteyen sebzedir
    def test_rapor_en_cok_su(self):
        self.assertEqual(ParselRaporu(self.servis).en_susuz_olmayan_parsel().ad, "Sera Yanı")

    # Sera parselinin metni sınıf adını içerir
    def test_sera_metni(self):
        self.assertIn("SeraParseli", str(self.servis._depo.bul(4)))

    # Olmayan parselin ekili bilgisi sorulamaz
    def test_olmayan_parsel_ekili_mi(self):
        with self.assertRaises(ParselBulunamadiHatasi):
            self.servis.ekili_mi(99)

    # Boş parsel doğrudan hasada hazır yapılamaz
    def test_atlamali_servis_gecisi(self):
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.durum_guncelle(1, "hasada_hazir")


if __name__ == "__main__":
    unittest.main()