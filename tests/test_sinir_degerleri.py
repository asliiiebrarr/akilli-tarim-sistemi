import unittest
from datetime import date

from app.modules.module_2.implementations import DamlaSulama, SalmaSulama, YagmurlamaSulama


# Alt sınıfların sınır değerlerini ve özellik güncellemelerini test eder
class TestSinirDegerleri(unittest.TestCase):
    # Tüm testlerde kullanılacak tarihi hazırlar
    def setUp(self):
        self.tarih = date(2026, 12, 9)

    # Çok geniş yarıçapta verim en düşük değerin altına inmemeli
    def test_yagmurlama_en_dusuk_verim(self):
        plan = YagmurlamaSulama("P1", "F1", 500, self.tarih, 100)
        self.assertAlmostEqual(plan.su_tuketimini_hesapla(), 1000)

    # Çok küçük miktarlarda süre en az bir dakika olmalı
    def test_sure_en_az_bir_dakika(self):
        self.assertEqual(DamlaSulama("P1", "F1", 1, self.tarih, 1000).sure_dakika_hesapla(), 1)
        self.assertEqual(SalmaSulama("P2", "F1", 1, self.tarih, 0.01).sure_dakika_hesapla(), 1)
        self.assertEqual(YagmurlamaSulama("P3", "F1", 1, self.tarih, 100).sure_dakika_hesapla(), 1)

    # Oluşturulduktan sonra özellik değişince hesap da değişmeli
    def test_ozellik_guncellenince_hesap_degisir(self):
        plan = DamlaSulama("P1", "F1", 500, self.tarih, 100)
        plan.damlatici_sayisi = 50
        self.assertEqual(plan.sure_dakika_hesapla(), 300)
        plan.su_litreleri = 1000
        self.assertAlmostEqual(plan.su_tuketimini_hesapla(), 1000 / 0.90)

    # Oluşturulduktan sonra da setter doğrulaması çalışmalı
    def test_sonradan_gecersiz_deger_reddedilir(self):
        plan = SalmaSulama("P1", "F1", 500, self.tarih, 10)
        with self.assertRaises(ValueError):
            plan.su_litreleri = -1
        with self.assertRaises(ValueError):
            plan.su_yuksekligi = 0
        with self.assertRaises(TypeError):
            plan.sulama_tarihi = "yarın"
        self.assertEqual(plan.su_litreleri, 500)

    # Mantıksal değerler sayı gibi kabul edilmemeli
    def test_bool_deger_reddedilir(self):
        with self.assertRaises(TypeError):
            DamlaSulama("P1", "F1", True, self.tarih, 10)
        with self.assertRaises(TypeError):
            DamlaSulama("P1", "F1", 500, self.tarih, True)
        with self.assertRaises(TypeError):
            YagmurlamaSulama("P1", "F1", 500, self.tarih, True)

    # Sayısal kimlikler kabul edilmeli, boşluk kimliği reddedilmeli
    def test_kimlik_turleri(self):
        plan = DamlaSulama(1, 2, 500, self.tarih, 10)
        self.assertEqual((plan.plan_kimligi, plan.tarla_kimligi), (1, 2))
        with self.assertRaises(ValueError):
            DamlaSulama("   ", "F1", 500, self.tarih, 10)

    # Ondalıklı su miktarı ve yarıçap kabul edilmeli
    def test_ondalikli_degerler(self):
        plan = YagmurlamaSulama("P1", "F1", 250.5, self.tarih, 7.5)
        self.assertGreater(plan.su_tuketimini_hesapla(), 250.5)
        self.assertGreaterEqual(plan.sure_dakika_hesapla(), 1)

    # Özet metni her türde durumu ve tarla bilgisini içermeli
    def test_ozet_ortak_bilgileri_icerir(self):
        planlar = [DamlaSulama("P1", "F1", 500, self.tarih, 10),
                   YagmurlamaSulama("P2", "F1", 500, self.tarih, 10),
                   SalmaSulama("P3", "F1", 500, self.tarih, 10)]
        for plan in planlar:
            self.assertIn("tarla: F1", plan.ozet_olustur())
            self.assertIn("durum: planlandi", plan.ozet_olustur())


if __name__ == "__main__":
    unittest.main()