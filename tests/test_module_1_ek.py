import unittest

from app.modules.module_1.exceptions import GecersizAlanHatasi, ParselBulunamadiHatasi
from app.modules.module_1.implementations import ParselServisi, SeraParseli
from app.modules.module_1.repository import ParselDeposu


# Sera parseli testleri
class SeraParseliTesti(unittest.TestCase):
    # Sera parseli doğru alanlarla oluşur
    def test_sera_olusur(self):
        p = SeraParseli(1, "Sera", 5, "Tın", 25)
        self.assertEqual(p.sera_sicakligi, 25)
        self.assertEqual(p.durum, "bos")
        self.assertEqual(p.toprak_turu, "tın")

    # Çok yüksek sıcaklık reddedilir
    def test_cok_sicak(self):
        with self.assertRaises(ValueError):
            SeraParseli(1, "a", 5, "kil", 60)

    # Çok düşük sıcaklık reddedilir
    def test_cok_soguk(self):
        with self.assertRaises(ValueError):
            SeraParseli(1, "a", 5, "kil", -10)

    # Sayı olmayan sıcaklık reddedilir
    def test_metin_sicaklik(self):
        with self.assertRaises(ValueError):
            SeraParseli(1, "a", 5, "kil", "sıcak")

    # Sıcaklık setter'ı geçerli değeri kabul eder
    def test_setter_gecerli(self):
        p = SeraParseli(1, "a", 5, "kil", 20)
        p.sera_sicakligi = 28
        self.assertEqual(p.sera_sicakligi, 28)

    # Sıcaklık setter'ı geçersiz değerde eski değeri korur
    def test_setter_eski_degeri_korur(self):
        p = SeraParseli(1, "a", 5, "kil", 20)
        with self.assertRaises(ValueError):
            p.sera_sicakligi = 100
        self.assertEqual(p.sera_sicakligi, 20)

    # Sera hesapları
    def test_sera_hesaplari(self):
        p = SeraParseli(1, "a", 5, "kil", 25)
        self.assertEqual(p.buyume_suresi_gun(), 120)
        self.assertEqual(p.tahmini_verim_kg(), 40000)
        self.assertEqual(p.su_ihtiyaci_litre(), 200000)

    # Sıcak serada su ihtiyacı yüzde 20 artar
    def test_sicak_serada_su_artar(self):
        p = SeraParseli(1, "a", 5, "kil", 35)
        self.assertEqual(p.su_ihtiyaci_litre(), 240000)

    # Sözlükten sera parseli üretilir
    def test_sozlukten_sera(self):
        veri = {"tur": "sera", "parsel_id": 1, "ad": "S", "alan_dekar": 5, "toprak_turu": "kil", "ozel_deger": 25}
        self.assertIsInstance(ParselServisi.sozlukten_parsel(veri), SeraParseli)


# Yeni servis metotları testleri
class YeniServisTesti(unittest.TestCase):
    # Her testte hazır servis kurulur
    def setUp(self):
        veriler = [
            {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
            {"tur": "sebze", "parsel_id": 2, "ad": "Sera Yanı", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
            {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
        ]
        self.servis = ParselServisi.listeden_kur(ParselDeposu(), veriler)

    # Toprak türüne göre toplam alan
    def test_toprak_turune_gore_alan(self):
        self.assertEqual(self.servis.toprak_turune_gore_alan("kil"), 18)

    # Toprak türü araması büyük küçük harf fark etmez
    def test_toprak_alan_buyuk_harf(self):
        self.assertEqual(self.servis.toprak_turune_gore_alan("KIL"), 18)

    # Olmayan toprak türünde sonuç sıfırdır
    def test_toprak_alan_yok(self):
        self.assertEqual(self.servis.toprak_turune_gore_alan("kum"), 0)

    # Başlangıçta tüm parseller boştur
    def test_durum_sayilari_baslangic(self):
        self.assertEqual(
            self.servis.durum_sayilari(),
            {"bos": 3, "ekili": 0, "buyuyor": 0, "hasada_hazir": 0},
        )

    # Ekimden sonra sayılar güncellenir
    def test_durum_sayilari_ekimden_sonra(self):
        self.servis.urun_ek(1, "Buğday")
        sayilar = self.servis.durum_sayilari()
        self.assertEqual(sayilar["ekili"], 1)
        self.assertEqual(sayilar["bos"], 2)

    # Alan güncelleme
    def test_alan_guncelle(self):
        p = self.servis.alan_guncelle(1, 20)
        self.assertEqual(p.alan_dekar, 20)

    # Geçersiz alan güncellemesi eski değeri korur
    def test_alan_guncelle_gecersiz(self):
        with self.assertRaises(GecersizAlanHatasi):
            self.servis.alan_guncelle(1, -1)
        self.assertEqual(self.servis._depo.bul(1).alan_dekar, 10)

    # Olmayan parselin alanı güncellenemez
    def test_alan_guncelle_yok(self):
        with self.assertRaises(ParselBulunamadiHatasi):
            self.servis.alan_guncelle(99, 5)

    # Parsel silme
    def test_parsel_sil(self):
        self.servis.parsel_sil(2)
        self.assertEqual(len(self.servis._depo), 2)
        with self.assertRaises(ParselBulunamadiHatasi):
            self.servis._depo.bul(2)

    # Olmayan parsel silinemez
    def test_parsel_sil_yok(self):
        with self.assertRaises(ParselBulunamadiHatasi):
            self.servis.parsel_sil(99)


if __name__ == "__main__":
    unittest.main()