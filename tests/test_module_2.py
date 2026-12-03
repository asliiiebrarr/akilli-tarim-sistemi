
import unittest
from datetime import date

from app.modules.module_2.base import IrrigationPlanBase


# Soyut sınıfı test edebilmek için en basit somut sınıf
class BasitPlan(IrrigationPlanBase):

    # Su tüketimi, planlanan su miktarına eşittir
    def su_tuketimini_hesapla(self):
        return self.su_litreleri

    # Sulama süresi sabit 30 dakikadır
    def sure_dakika_hesapla(self):
        return 30


# Plan oluşturma ve doğrulama testleri
class TestPlanOlusturma(unittest.TestCase):

    # Her testte kullanılacak geçerli bilgileri hazırlar
    def setUp(self):
        self.plan_tarihi = date(2026, 12, 3)

    # Geçerli bilgilerle plan oluşturulabilmeli
    def test_gecerli_plan_olusturma(self):
        plan = BasitPlan("P1", "F1", 500, self.plan_tarihi)
        self.assertEqual(plan.plan_kimligi, "P1")
        self.assertEqual(plan.tarla_kimligi, "F1")
        self.assertEqual(plan.su_litreleri, 500)
        self.assertEqual(plan.durum, "planlandi")

    # Soyut sınıftan doğrudan nesne oluşturulamamalı
    def test_soyut_siniftan_nesne_olusturulamamasi(self):
        with self.assertRaises(TypeError):
            IrrigationPlanBase("P1", "F1", 500, self.plan_tarihi)

    # Sıfır veya negatif su miktarı kabul edilmemeli
    def test_gecersiz_su_miktarinin_reddedilmesi(self):
        with self.assertRaises(ValueError):
            BasitPlan("P1", "F1", 0, self.plan_tarihi)
        with self.assertRaises(ValueError):
            BasitPlan("P1", "F1", -10, self.plan_tarihi)

    # Sayısal olmayan su miktarı kabul edilmemeli
    def test_sayisal_olmayan_su_miktarinin_reddedilmesi(self):
        with self.assertRaises(TypeError):
            BasitPlan("P1", "F1", "çok", self.plan_tarihi)

    # Tarih türünde olmayan değer kabul edilmemeli
    def test_gecersiz_tarihin_reddedilmesi(self):
        with self.assertRaises(TypeError):
            BasitPlan("P1", "F1", 500, "2026-12-03")

    # Boş kimlikler kabul edilmemeli
    def test_bos_kimliklerin_reddedilmesi(self):
        with self.assertRaises(ValueError):
            BasitPlan("", "F1", 500, self.plan_tarihi)
        with self.assertRaises(ValueError):
            BasitPlan("P1", None, 500, self.plan_tarihi)

    # Geçersiz durum reddedilmeli, geçerli durum kabul edilmeli
    def test_durum_dogrulamasi(self):
        plan = BasitPlan("P1", "F1", 500, self.plan_tarihi)
        plan.durum = "calisiyor"
        self.assertEqual(plan.durum, "calisiyor")
        with self.assertRaises(ValueError):
            plan.durum = "bilinmeyen"

    # Özet oluşturma metodu, soyut metotların sonuçlarını kullanmalı
    def test_ozet_soyut_metotlari_kullanir(self):
        plan = BasitPlan("P1", "F1", 500, self.plan_tarihi)
        self.assertIn("500.0 L", plan.ozet_olustur())
        self.assertIn("30 dk", plan.ozet_olustur())


if __name__ == "__main__":
    unittest.main()
