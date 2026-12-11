import os
import tempfile
import unittest

from app.modules.module_1.implementations import ParselServisi, SeraParseli, TahilParseli
from app.modules.module_1.repository import ParselDeposu

VERILER = [
    {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
    {"tur": "sebze", "parsel_id": 2, "ad": "Sera Yanı", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
    {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
    {"tur": "sera", "parsel_id": 4, "ad": "Sera", "alan_dekar": 2, "toprak_turu": "Tın", "ozel_deger": 25},
]


# Sözlüğe çevirme testleri
class SozlukTesti(unittest.TestCase):
    # Tahıl parseli doğru sözlüğe çevrilir
    def test_tahil_sozluk(self):
        p = TahilParseli(1, "Kuzey", 10, "Kil", "Buğday")
        self.assertEqual(p.sozluge_cevir()["tur"], "tahil")
        self.assertEqual(p.sozluge_cevir()["ozel_deger"], "buğday")

    # Sera parseli doğru sözlüğe çevrilir
    def test_sera_sozluk(self):
        p = SeraParseli(4, "Sera", 2, "Tın", 25)
        self.assertEqual(p.sozluge_cevir()["ozel_deger"], 25)

    # Sözlük listesi parsel sayısı kadardır
    def test_sozluk_listesi(self):
        servis = ParselServisi.listeden_kur(ParselDeposu(), VERILER)
        self.assertEqual(len(servis._depo.sozluk_listesi()), 4)


# JSON kaydetme ve yükleme testleri
class JsonTesti(unittest.TestCase):
    # Her testte geçici dosya yolu hazırlanır
    def setUp(self):
        self.klasor = tempfile.TemporaryDirectory()
        self.yol = os.path.join(self.klasor.name, "parseller.json")

    # Geçici klasör temizlenir
    def tearDown(self):
        self.klasor.cleanup()

    # Kaydedilen dosya oluşur
    def test_kaydet_dosya_olusur(self):
        servis = ParselServisi.listeden_kur(ParselDeposu(), VERILER)
        servis.json_kaydet(self.yol)
        self.assertTrue(os.path.exists(self.yol))

    # Kaydedip yükleyince aynı parseller gelir
    def test_kaydet_yukle_gidis_donus(self):
        servis = ParselServisi.listeden_kur(ParselDeposu(), VERILER)
        servis.json_kaydet(self.yol)
        yeni = ParselServisi.json_yukle(ParselDeposu(), self.yol)
        self.assertEqual(len(yeni._depo), 4)
        self.assertEqual(yeni._depo.bul(1).ad, "Kuzey")
        self.assertEqual(yeni._depo.bul(4).sera_sicakligi, 25)

    # Olmayan dosya hata verir
    def test_olmayan_dosya(self):
        with self.assertRaises(FileNotFoundError):
            ParselDeposu.json_oku(os.path.join(self.klasor.name, "yok.json"))


# Rapor metotları testleri
class RaporTesti(unittest.TestCase):
    # Her testte hazır servis kurulur
    def setUp(self):
        self.servis = ParselServisi.listeden_kur(ParselDeposu(), VERILER)

    # Tür özeti her türden birer parsel gösterir
    def test_tur_ozeti(self):
        ozet = self.servis.tur_ozeti()
        self.assertEqual(ozet["TahilParseli"], 1)
        self.assertEqual(len(ozet), 4)

    # Toplam verim dört parselin toplamıdır
    def test_toplam_verim(self):
        self.assertEqual(self.servis.toplam_verim(), 4000 + 15000 + 4000 + 16000)

    # En büyük parsel Kuzey'dir
    def test_en_buyuk(self):
        self.assertEqual(self.servis.en_buyuk_parsel().ad, "Kuzey")

    # Boş depoda en büyük parsel yoktur
    def test_en_buyuk_bos_depo(self):
        self.assertIsNone(ParselServisi(ParselDeposu()).en_buyuk_parsel())

    # Sıralama büyükten küçüğe gelir
    def test_alana_gore_sirala(self):
        alanlar = [p.alan_dekar for p in self.servis.alana_gore_sirala()]
        self.assertEqual(alanlar, [10, 8, 5, 2])


if __name__ == "__main__":
    unittest.main()