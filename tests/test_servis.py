import unittest
from datetime import date

from app.modules.module_2.hatalar import BilinmeyenSulamaTuruHatasi, GecersizDurumGecisiHatasi
from app.modules.module_2.implementations import DamlaSulama, SalmaSulama, YagmurlamaSulama
from app.modules.module_2.repository import MukerrerPlanHatasi, PlanBulunamadiHatasi, SulamaPlaniDeposu
from app.modules.module_2.servis import BosParselHatasi, SulamaServisi


# Servisin plan oluşturma ve durum yönetimi kurallarını test eder
class TestSulamaServisi(unittest.TestCase):
    # Parsel bilgisini dışarıdan veren sözlükle servisi hazırlar
    def setUp(self):
        self.tarlalar = {"F1": "planted", "F2": "growing", "F3": "empty"}
        self.depo = SulamaPlaniDeposu()
        self.servis = SulamaServisi(self.depo, self.tarlalar.get)
        self.tarih = date(2026, 12, 7)

    # Ekili parsele plan oluşturulup depoya eklenmeli
    def test_ekili_parsele_plan_olusturulur(self):
        plan = self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.assertIsInstance(plan, DamlaSulama)
        self.assertEqual(plan.durum, "planlandi")
        self.assertIs(self.depo.kimlige_gore_bul("P1"), plan)

    # Her sulama türü kendi sınıfından plan üretmeli
    def test_her_tur_kendi_sinifini_uretir(self):
        damla = self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        yagmurlama = self.servis.plan_olustur("yagmurlama", "P2", "F2", 300, self.tarih, 8)
        salma = self.servis.plan_olustur("salma", "P3", "F2", 300, self.tarih, 10)
        self.assertIsInstance(damla, DamlaSulama)
        self.assertIsInstance(yagmurlama, YagmurlamaSulama)
        self.assertIsInstance(salma, SalmaSulama)
        self.assertEqual(len(self.depo), 3)

    # Boş parsele plan yapılamamalı ve depoya hiçbir şey eklenmemeli
    def test_bos_parsele_plan_yapilamaz(self):
        with self.assertRaises(BosParselHatasi) as baglam:
            self.servis.plan_olustur("damla", "P1", "F3", 500, self.tarih, 100)
        self.assertEqual(baglam.exception.tarla_kimligi, "F3")
        self.assertEqual(len(self.depo), 0)

    # Kayıtlı olmayan parsele plan yapılamamalı
    def test_kayitsiz_parsele_plan_yapilamaz(self):
        with self.assertRaises(BosParselHatasi):
            self.servis.plan_olustur("damla", "P1", "F99", 500, self.tarih, 100)

    # Parsel sonradan boşalırsa yeni plan reddedilmeli
    def test_parsel_durumu_guncel_okunur(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.tarlalar["F1"] = "empty"
        with self.assertRaises(BosParselHatasi):
            self.servis.plan_olustur("damla", "P2", "F1", 500, self.tarih, 100)

    # Bilinmeyen tür reddedilmeli
    def test_bilinmeyen_tur_reddedilir(self):
        with self.assertRaises(BilinmeyenSulamaTuruHatasi):
            self.servis.plan_olustur("buharli", "P1", "F1", 500, self.tarih)

    # Geçersiz bilgiyle plan oluşturulamamalı ve depo bozulmamalı
    def test_gecersiz_bilgi_depoya_girmez(self):
        with self.assertRaises(ValueError):
            self.servis.plan_olustur("damla", "P1", "F1", -5, self.tarih, 100)
        self.assertEqual(len(self.depo), 0)

    # Aynı kimlikle ikinci plan reddedilmeli
    def test_ayni_kimlik_reddedilir(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        with self.assertRaises(MukerrerPlanHatasi):
            self.servis.plan_olustur("salma", "P1", "F2", 300, self.tarih, 10)

    # Başlat ve bitir sırasıyla durumu değiştirmeli
    def test_baslat_ve_bitir(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.assertEqual(self.servis.sulamayi_baslat("P1").durum, "calisiyor")
        self.assertEqual(self.servis.sulamayi_bitir("P1").durum, "tamamlandi")

    # Başlatmadan bitirmeye izin verilmemeli
    def test_baslatmadan_bitirilemez(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.sulamayi_bitir("P1")

    # Olmayan plan için işlem yapılınca hata çıkmalı
    def test_olmayan_plan_icin_hata(self):
        with self.assertRaises(PlanBulunamadiHatasi):
            self.servis.sulamayi_baslat("YOK")

    # Simülasyon türe göre tüketim ve süre vermeli, planı tamamlamalı
    def test_simulasyon_tur_degerlerini_dondurur(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.servis.plan_olustur("salma", "P2", "F2", 500, self.tarih, 10)
        tuketim, sure = self.servis.sulamayi_simule_et("P1")
        self.assertAlmostEqual(tuketim, 500 / 0.90)
        self.assertEqual(sure, 150)
        tuketim2, sure2 = self.servis.sulamayi_simule_et("P2")
        self.assertAlmostEqual(tuketim2, 500 / 0.60)
        self.assertEqual(sure2, 60)
        self.assertEqual(self.depo.kimlige_gore_bul("P1").durum, "tamamlandi")

    # Yağışlı günde plan atlanmalı, kurak günde dokunulmamalı
    def test_yagisli_gunde_atla(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.assertFalse(self.servis.yagisli_gunde_atla("P1", 2))
        self.assertEqual(self.depo.kimlige_gore_bul("P1").durum, "planlandi")
        self.assertTrue(self.servis.yagisli_gunde_atla("P1", 10))
        self.assertEqual(self.depo.kimlige_gore_bul("P1").durum, "atlandi")

    # Çalışan sulama yağış yüzünden atlanamamalı
    def test_calisan_sulama_yagista_atlanamaz(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.servis.sulamayi_baslat("P1")
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.yagisli_gunde_atla("P1", 10)

    # Özel eşik değeri yağışlı gün kararını değiştirmeli
    def test_ozel_yagis_esigi(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.assertFalse(self.servis.yagisli_gunde_atla("P1", 10, esik_mm=20))

    # Negatif yağış miktarı reddedilmeli
    def test_negatif_yagis_reddedilir(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        with self.assertRaises(ValueError):
            self.servis.yagisli_gunde_atla("P1", -1)

    # Yağışlı günde o tarihteki yalnızca planlanmış sulamalar atlanmalı
    def test_yagisli_gunu_isle(self):
        diger_tarih = date(2026, 12, 8)
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.servis.plan_olustur("salma", "P2", "F2", 300, self.tarih, 10)
        self.servis.plan_olustur("yagmurlama", "P3", "F2", 300, self.tarih, 8)
        self.servis.plan_olustur("damla", "P4", "F1", 200, diger_tarih, 20)
        self.servis.sulamayi_baslat("P3")
        atlananlar = self.servis.yagisli_gunu_isle(self.tarih, 12)
        self.assertEqual([plan.plan_kimligi for plan in atlananlar], ["P1", "P2"])
        self.assertEqual(self.depo.kimlige_gore_bul("P3").durum, "calisiyor")
        self.assertEqual(self.depo.kimlige_gore_bul("P4").durum, "planlandi")

    # Kurak günde hiçbir plan atlanmamalı
    def test_kurak_gunde_plan_atlanmaz(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 100)
        self.assertEqual(self.servis.yagisli_gunu_isle(self.tarih, 1), [])
        self.assertEqual(self.depo.kimlige_gore_bul("P1").durum, "planlandi")

    # Yanlış türde bağımlılık verilince servis kurulamamalı
    def test_gecersiz_bagimliliklar_reddedilir(self):
        with self.assertRaises(TypeError):
            SulamaServisi([], self.tarlalar.get)
        with self.assertRaises(TypeError):
            SulamaServisi(self.depo, "F1")


if __name__ == "__main__":
    unittest.main()