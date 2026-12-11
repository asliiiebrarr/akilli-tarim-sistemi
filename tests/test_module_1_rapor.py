import unittest

from app.modules.module_1.implementations import (
    MeyveBahcesiParseli,
    ParselServisi,
    SebzeParseli,
    TahilParseli,
)
from app.modules.module_1.rapor import ParselRaporu
from app.modules.module_1.repository import ParselDeposu

VERILER = [
    {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
    {"tur": "sebze", "parsel_id": 2, "ad": "Sera Yanı", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
    {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
]


# Rapor sınıfı testleri
class RaporSinifiTesti(unittest.TestCase):
    # Her testte hazır servis ve rapor kurulur
    def setUp(self):
        self.servis = ParselServisi.listeden_kur(ParselDeposu(), VERILER)
        self.rapor = ParselRaporu(self.servis)

    # Türe göre alanlar
    def test_tur_alanlari(self):
        alanlar = self.rapor.tur_alanlari()
        self.assertEqual(alanlar["TahilParseli"], 10)
        self.assertEqual(alanlar["SebzeParseli"], 5)
        self.assertEqual(alanlar["MeyveBahcesiParseli"], 8)

    # Türe göre verimler
    def test_tur_verimleri(self):
        verimler = self.rapor.tur_verimleri()
        self.assertEqual(verimler["TahilParseli"], 4000)
        self.assertEqual(verimler["SebzeParseli"], 15000)
        self.assertEqual(verimler["MeyveBahcesiParseli"], 4000)

    # Türe göre su ihtiyaçları
    def test_tur_su(self):
        su = self.rapor.tur_su_ihtiyaclari()
        self.assertEqual(su["TahilParseli"], 2500000)
        self.assertEqual(su["SebzeParseli"], 3000000)
        self.assertEqual(su["MeyveBahcesiParseli"], 1500000)

    # Aynı türden iki parsel toplanır
    def test_ayni_tur_toplanir(self):
        self.servis.parsel_ekle(TahilParseli(4, "Doğu", 6, "kil", "arpa"))
        self.assertEqual(self.rapor.tur_alanlari()["TahilParseli"], 16)

    # Ortalama verim dekar başına
    def test_ortalama_verim(self):
        self.assertAlmostEqual(self.rapor.ortalama_verim_dekar(), 23000 / 23)

    # Boş depoda ortalama sıfırdır
    def test_ortalama_bos_depo(self):
        self.assertEqual(ParselRaporu(ParselServisi(ParselDeposu())).ortalama_verim_dekar(), 0)

    # Toplam alan hektar
    def test_toplam_hektar(self):
        self.assertAlmostEqual(self.rapor.toplam_alan_hektar(), 2.3)

    # En çok su isteyen parsel sebzedir
    def test_en_cok_su(self):
        self.assertEqual(self.rapor.en_susuz_olmayan_parsel().ad, "Sera Yanı")

    # Boş depoda en çok su isteyen yoktur
    def test_en_cok_su_bos(self):
        self.assertIsNone(ParselRaporu(ParselServisi(ParselDeposu())).en_susuz_olmayan_parsel())

    # Durum raporu tüm durumları yazar
    def test_durum_raporu(self):
        metin = self.rapor.durum_raporu()
        self.assertIn("bos: 3", metin)
        self.assertIn("ekili: 0", metin)

    # Özet metni başlık ve sayıları içerir
    def test_ozet_metni(self):
        self.servis.urun_ek(1, "Buğday")
        metin = self.rapor.ozet_metni()
        self.assertIn("PARSEL ÖZET RAPORU", metin)
        self.assertIn("Parsel sayısı: 3", metin)
        self.assertIn("Toplam alan: 10 dekar", metin)


# Karşılaştırma testleri
class KarsilastirmaTesti(unittest.TestCase):
    # Aynı kimlikli parseller eşittir
    def test_esitlik(self):
        a = TahilParseli(1, "a", 5, "kil", "arpa")
        b = SebzeParseli(1, "b", 9, "tın", 3)
        self.assertEqual(a, b)

    # Farklı kimlikli parseller eşit değildir
    def test_esit_degil(self):
        a = TahilParseli(1, "a", 5, "kil", "arpa")
        b = TahilParseli(2, "a", 5, "kil", "arpa")
        self.assertNotEqual(a, b)

    # Parsel başka türle karşılaştırılınca eşit değildir
    def test_baska_tur(self):
        self.assertNotEqual(TahilParseli(1, "a", 5, "kil", "arpa"), "metin")

    # Küçüktür alana göre çalışır
    def test_kucuktur(self):
        kucuk = TahilParseli(1, "a", 5, "kil", "arpa")
        buyuk = MeyveBahcesiParseli(2, "b", 20, "kil", 10)
        self.assertTrue(kucuk < buyuk)
        self.assertFalse(buyuk < kucuk)

    # sorted fonksiyonu alana göre sıralar
    def test_sorted(self):
        liste = [
            TahilParseli(1, "a", 30, "kil", "arpa"),
            TahilParseli(2, "b", 10, "kil", "arpa"),
            TahilParseli(3, "c", 20, "kil", "arpa"),
        ]
        self.assertEqual([p.parsel_id for p in sorted(liste)], [2, 3, 1])

    # Parsel küme içinde kimliğiyle tutulur
    def test_hash(self):
        a = TahilParseli(1, "a", 5, "kil", "arpa")
        b = TahilParseli(1, "z", 9, "kil", "buğday")
        self.assertEqual(len({a, b}), 1)

    # repr kimliği ve adı içerir
    def test_repr(self):
        metin = repr(TahilParseli(7, "Kuzey", 5, "kil", "arpa"))
        self.assertIn("id=7", metin)
        self.assertIn("TahilParseli", metin)


if __name__ == "__main__":
    unittest.main()