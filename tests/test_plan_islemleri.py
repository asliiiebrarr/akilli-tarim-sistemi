import unittest
from datetime import date

from app.modules.module_2.hatalar import BilinmeyenSulamaTuruHatasi, GecersizDurumGecisiHatasi, SulamaHatasi
from app.modules.module_2.implementations import DamlaSulama, SalmaSulama, YagmurlamaSulama
from app.modules.module_2.plan_islemleri import PlanIslemleri


# Durum geçişi kurallarını test eder
class TestDurumGecisleri(unittest.TestCase):
    # Her testte taze bir plan ve işlem nesnesi hazırlar
    def setUp(self):
        self.islemler = PlanIslemleri()
        self.plan = DamlaSulama("P1", "F1", 500, date(2026, 12, 5), 100)

    # Normal akış: planlandi -> calisiyor -> tamamlandi
    def test_normal_akis(self):
        self.islemler.baslat(self.plan)
        self.assertEqual(self.plan.durum, "calisiyor")
        self.islemler.tamamla(self.plan)
        self.assertEqual(self.plan.durum, "tamamlandi")

    # Başlamamış plan atlanabilmeli
    def test_planlanan_atlanabilir(self):
        self.islemler.atla(self.plan)
        self.assertEqual(self.plan.durum, "atlandi")

    # Başlamadan tamamlamaya izin verilmemeli ve durum değişmemeli
    def test_baslamadan_tamamlanamaz(self):
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.islemler.tamamla(self.plan)
        self.assertEqual(self.plan.durum, "planlandi")

    # Tamamlanmış plan tekrar başlatılamamalı
    def test_tamamlanan_tekrar_baslatilamaz(self):
        self.islemler.baslat(self.plan)
        self.islemler.tamamla(self.plan)
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.islemler.baslat(self.plan)

    # Çalışan plan atlanamamalı, atlanan plan başlatılamamalı
    def test_calisan_atlanamaz_atlanan_baslatilamaz(self):
        self.islemler.baslat(self.plan)
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.islemler.atla(self.plan)
        diger = SalmaSulama("P2", "F1", 300, date(2026, 12, 5), 10)
        self.islemler.atla(diger)
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.islemler.baslat(diger)

    # Tanımsız durum adı ValueError vermeli
    def test_tanimsiz_durum_reddedilir(self):
        with self.assertRaises(ValueError):
            self.islemler.durum_degistir(self.plan, "ucuyor")

    # Plan olmayan nesne TypeError vermeli
    def test_plan_olmayan_nesne_reddedilir(self):
        with self.assertRaises(TypeError):
            self.islemler.baslat("P1")

    # Özel hata ortak hata sınıfından türemeli ve durumları taşımalı
    def test_ozel_hata_yapisi(self):
        with self.assertRaises(SulamaHatasi) as baglam:
            self.islemler.tamamla(self.plan)
        self.assertEqual(baglam.exception.eski_durum, "planlandi")
        self.assertEqual(baglam.exception.yeni_durum, "tamamlandi")

    # Aynı işlem her sulama türünde aynı şekilde çalışmalı
    def test_her_turde_ayni_gecis_kurali(self):
        planlar = [self.plan,
                   YagmurlamaSulama("P3", "F1", 300, date(2026, 12, 5), 8),
                   SalmaSulama("P4", "F1", 300, date(2026, 12, 5), 10)]
        for plan in planlar:
            self.islemler.baslat(plan)
            self.assertEqual(plan.durum, "calisiyor")


# Sınıf metotlarını ve statik metotları test eder
class TestPlanUretimiVeYardimcilar(unittest.TestCase):
    # Metin tarihli sözlükten doğru türde plan üretilmeli
    def test_sozlukten_plan_olustur_metin_tarih(self):
        veri = {"tur": "damla", "plan_kimligi": "P1", "tarla_kimligi": "F1", "su_litreleri": 400,
                "sulama_tarihi": "2026-12-05", "damlatici_sayisi": 50}
        plan = PlanIslemleri.sozlukten_plan_olustur(veri)
        self.assertIsInstance(plan, DamlaSulama)
        self.assertEqual(plan.sulama_tarihi, date(2026, 12, 5))
        self.assertEqual(plan.damlatici_sayisi, 50)

    # Tür adına göre üç farklı sınıf üretilmeli
    def test_sozlukten_plan_olustur_turu_secer(self):
        temel = {"plan_kimligi": "P2", "tarla_kimligi": "F1", "su_litreleri": 400,
                 "sulama_tarihi": date(2026, 12, 5)}
        yagmurlama = PlanIslemleri.sozlukten_plan_olustur({**temel, "tur": "yagmurlama", "yagmurlama_yaricapi": 8})
        salma = PlanIslemleri.sozlukten_plan_olustur({**temel, "tur": "salma", "su_yuksekligi": 12})
        self.assertIsInstance(yagmurlama, YagmurlamaSulama)
        self.assertIsInstance(salma, SalmaSulama)

    # Sözlük bozulmamalı, aynı sözlükle tekrar plan üretilebilmeli
    def test_sozlukten_plan_olustur_sozlugu_bozmaz(self):
        veri = {"tur": "salma", "plan_kimligi": "P5", "tarla_kimligi": "F1", "su_litreleri": 400,
                "sulama_tarihi": "2026-12-05", "su_yuksekligi": 12}
        PlanIslemleri.sozlukten_plan_olustur(veri)
        self.assertEqual(veri["tur"], "salma")
        self.assertEqual(veri["sulama_tarihi"], "2026-12-05")

    # Bilinmeyen veya eksik tür özel hata vermeli
    def test_bilinmeyen_tur_reddedilir(self):
        with self.assertRaises(BilinmeyenSulamaTuruHatasi):
            PlanIslemleri.sozlukten_plan_olustur({"tur": "buharli", "plan_kimligi": "P1"})
        with self.assertRaises(BilinmeyenSulamaTuruHatasi):
            PlanIslemleri.sozlukten_plan_olustur({"plan_kimligi": "P1"})

    # Bozuk tarih metni ValueError vermeli
    def test_bozuk_tarih_reddedilir(self):
        veri = {"tur": "damla", "plan_kimligi": "P1", "tarla_kimligi": "F1", "su_litreleri": 400,
                "sulama_tarihi": "yarin", "damlatici_sayisi": 5}
        with self.assertRaises(ValueError):
            PlanIslemleri.sozlukten_plan_olustur(veri)

    # Bugün için plan, tarihi otomatik bugün almalı
    def test_bugun_icin_plan_olustur(self):
        plan = PlanIslemleri.bugun_icin_plan_olustur("salma", "P3", "F2", 600, 12)
        self.assertIsInstance(plan, SalmaSulama)
        self.assertEqual(plan.sulama_tarihi, date.today())
        self.assertEqual(plan.su_yuksekligi, 12)
        with self.assertRaises(BilinmeyenSulamaTuruHatasi):
            PlanIslemleri.bugun_icin_plan_olustur("buharli", "P3", "F2", 600)

    # Litre-metreküp çevrimi doğru olmalı ve geçersiz girdiyi reddetmeli
    def test_litreyi_metrekupe_cevir(self):
        self.assertEqual(PlanIslemleri.litreyi_metrekupe_cevir(2500), 2.5)
        with self.assertRaises(ValueError):
            PlanIslemleri.litreyi_metrekupe_cevir(-1)
        with self.assertRaises(TypeError):
            PlanIslemleri.litreyi_metrekupe_cevir("100")

    # Yağış eşiği varsayılan ve özel değerle doğru çalışmalı
    def test_yagisli_mi(self):
        self.assertTrue(PlanIslemleri.yagisli_mi(10))
        self.assertTrue(PlanIslemleri.yagisli_mi(5))
        self.assertFalse(PlanIslemleri.yagisli_mi(2))
        self.assertFalse(PlanIslemleri.yagisli_mi(10, esik_mm=20))
        with self.assertRaises(ValueError):
            PlanIslemleri.yagisli_mi(-3)


if __name__ == "__main__":
    unittest.main()