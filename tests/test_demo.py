import io
import unittest
from contextlib import redirect_stdout
from datetime import date

from app.modules.module_2 import demo
from app.modules.module_2.raporlama import SulamaRaporServisi
from app.modules.module_2.repository import SulamaPlaniDeposu
from app.modules.module_2.servis import BosParselHatasi, SulamaServisi


# Demo senaryosunun hatasız çalıştığını ve beklenen çıktıları verdiğini test eder
class TestDemo(unittest.TestCase):
    # Demo çıktısını yakalayıp metin olarak döndürür
    def cikti_al(self):
        tampon = io.StringIO()
        with redirect_stdout(tampon):
            demo.main()
        return tampon.getvalue()

    # Demo hata vermeden tamamlanmalı ve bütün bölümleri yazmalı
    def test_demo_butun_bolumleri_calistirir(self):
        cikti = self.cikti_al()
        for bolum in ("1. Planlar", "2. Boş parsele", "3. Sulama", "4. Yağışlı", "5. Hatalı", "6. Raporlar"):
            self.assertIn(bolum, cikti)

    # Demo türe göre hesaplanan değerleri göstermeli
    def test_demo_tur_degerlerini_gosterir(self):
        cikti = self.cikti_al()
        self.assertIn("DamlaSulama #P1", cikti)
        self.assertIn("YagmurlamaSulama #P2", cikti)
        self.assertIn("555.6 litre", cikti)
        self.assertIn("370.4 litre", cikti)

    # Demo kuralların reddettiği durumları göstermeli
    def test_demo_reddedilen_islemleri_gosterir(self):
        cikti = self.cikti_al()
        self.assertIn("kayıtsız parsele sulama planı yapılamaz: F3", cikti)
        self.assertIn("'planlandi' durumundan 'tamamlandi' durumuna geçilemez", cikti)
        self.assertIn("Yağış nedeniyle atlananlar: ['P3']", cikti)

    # Demo art arda iki kez çalışınca aynı sonucu vermeli
    def test_demo_tekrar_calisabilir(self):
        self.assertEqual(self.cikti_al(), self.cikti_al())


# Modülün parçalarını birlikte kullanan uçtan uca akışı test eder
class TestUctanUcaAkis(unittest.TestCase):
    # Parsel bilgisini dışarıdan veren sözlükle servisleri hazırlar
    def setUp(self):
        self.tarlalar = {"F1": "planted", "F2": "growing", "F3": "empty"}
        self.depo = SulamaPlaniDeposu()
        self.servis = SulamaServisi(self.depo, self.tarlalar.get)
        self.rapor = SulamaRaporServisi(self.depo)

    # Plan, simülasyon, yağış ve rapor adımları birbiriyle tutarlı çalışmalı
    def test_tam_akis(self):
        self.servis.plan_olustur("damla", "P1", "F1", 500, date(2026, 12, 1), 100)
        self.servis.plan_olustur("yagmurlama", "P2", "F2", 300, date(2026, 12, 5), 8)
        self.servis.plan_olustur("salma", "P3", "F1", 400, date(2026, 12, 10), 10)
        self.servis.sulamayi_simule_et("P1")
        self.servis.sulamayi_simule_et("P2")
        self.servis.yagisli_gunu_isle(date(2026, 12, 10), 14)
        aylik = self.rapor.aylik_su_tuketim_raporu(2026, 12)
        self.assertEqual(aylik["tamamlanan_sayisi"], 2)
        self.assertEqual(aylik["atlanan_sayisi"], 1)
        self.assertAlmostEqual(aylik["toplam_tuketim"], 500 / 0.90 + 300 / 0.81)

    # Boş parsel reddedilince depo ve rapor etkilenmemeli
    def test_reddedilen_plan_rapora_girmez(self):
        with self.assertRaises(BosParselHatasi):
            self.servis.plan_olustur("damla", "P1", "F3", 500, date(2026, 12, 1), 100)
        self.assertEqual(len(self.depo), 0)
        self.assertEqual(self.rapor.aylik_su_tuketim_raporu(2026, 12)["toplam_tuketim"], 0)

    # Parsel sonradan ekilince plan yapılabilmeli
    def test_parsel_ekilince_plan_yapilir(self):
        self.tarlalar["F3"] = "planted"
        plan = self.servis.plan_olustur("salma", "P1", "F3", 400, date(2026, 12, 1), 10)
        self.assertEqual(plan.tarla_kimligi, "F3")


if __name__ == "__main__":
    unittest.main()