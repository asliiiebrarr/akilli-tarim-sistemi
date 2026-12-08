import unittest
from datetime import date

from app.modules.module_2.base import SulamaPlaniTaban
from app.modules.module_2.implementations import DamlaSulama, SalmaSulama, YagmurlamaSulama
from app.modules.module_2.plan_islemleri import PlanIslemleri
from app.modules.module_2.raporlama import SulamaRaporServisi
from app.modules.module_2.repository import SulamaPlaniDeposu


# Raporlama servisini farklı türde ve durumda planlarla test eder
class TestSulamaRaporServisi(unittest.TestCase):
    # Karışık durumdaki yedi planla dolu bir depo ve rapor servisi hazırlar
    def setUp(self):
        islemler = PlanIslemleri()
        self.p1 = DamlaSulama("P1", "F1", 500, date(2026, 12, 1), 100)
        self.p2 = DamlaSulama("P2", "F1", 400, date(2026, 12, 15), 50)
        self.p3 = SalmaSulama("P3", "F2", 300, date(2026, 12, 20), 10)
        self.p4 = YagmurlamaSulama("P4", "F2", 400, date(2026, 12, 25), 10)
        self.p5 = DamlaSulama("P5", "F1", 200, date(2026, 12, 28), 20)
        self.p6 = DamlaSulama("P6", "F2", 100, date(2026, 11, 30), 10)
        self.p7 = SalmaSulama("P7", "F1", 600, date(2027, 1, 2), 10)
        for plan in (self.p1, self.p2, self.p3, self.p6, self.p7):
            islemler.baslat(plan)
            islemler.tamamla(plan)
        islemler.atla(self.p4)
        self.depo = SulamaPlaniDeposu([self.p1, self.p2, self.p3, self.p4, self.p5, self.p6, self.p7])
        self.rapor = SulamaRaporServisi(self.depo)

    # Türe göre tüketim yalnızca tamamlananları kendi formülüyle toplamalı
    def test_ture_gore_su_tuketimi(self):
        self.assertAlmostEqual(self.rapor.ture_gore_su_tuketimi(DamlaSulama), 1000 / 0.90)
        self.assertAlmostEqual(self.rapor.ture_gore_su_tuketimi(SalmaSulama), 900 / 0.60)
        self.assertEqual(self.rapor.ture_gore_su_tuketimi(YagmurlamaSulama), 0)

    # Tamamlanmamış planlar da sayılmak istenirse sonuç artmalı
    def test_tum_planlar_dahil_edilebilir(self):
        self.assertAlmostEqual(self.rapor.ture_gore_su_tuketimi(DamlaSulama, sadece_tamamlananlar=False), 1200 / 0.90)
        self.assertAlmostEqual(self.rapor.ture_gore_su_tuketimi(YagmurlamaSulama, sadece_tamamlananlar=False), 400 / 0.80)

    # Taban sınıf verilince bütün türler birlikte toplanmalı (çok biçimlilik)
    def test_taban_sinif_butun_turleri_toplar(self):
        beklenen = 1000 / 0.90 + 900 / 0.60
        self.assertAlmostEqual(self.rapor.ture_gore_su_tuketimi(SulamaPlaniTaban), beklenen)

    # Geçersiz sınıf verilince hata çıkmalı
    def test_gecersiz_sinif_reddedilir(self):
        with self.assertRaises(TypeError):
            self.rapor.ture_gore_su_tuketimi(str)

    # Tüm türlerin tüketimi tür adıyla sözlükte dönmeli
    def test_tum_turlerin_su_tuketimi(self):
        sonuc = self.rapor.tum_turlerin_su_tuketimi()
        self.assertEqual(set(sonuc), {"damla", "yagmurlama", "salma"})
        self.assertAlmostEqual(sonuc["damla"], 1000 / 0.90)
        self.assertAlmostEqual(sonuc["salma"], 900 / 0.60)
        self.assertEqual(sonuc["yagmurlama"], 0)

    # Parsel geçmişi o parselin planlarını tarih sırasıyla vermeli
    def test_parsel_gecmisi_tarih_sirali(self):
        self.assertEqual(self.rapor.parsel_gecmisi("F1"), [self.p1, self.p2, self.p5, self.p7])
        self.assertEqual(self.rapor.parsel_gecmisi("F2"), [self.p6, self.p3, self.p4])

    # Planı olmayan parselin geçmişi boş olmalı
    def test_plansiz_parsel_gecmisi_bos(self):
        self.assertEqual(self.rapor.parsel_gecmisi("F99"), [])

    # Aralık raporu yalnızca o ayın tamamlananlarını saymalı
    def test_aylik_rapor_aralik(self):
        rapor = self.rapor.aylik_su_tuketim_raporu(2026, 12)
        self.assertEqual((rapor["yil"], rapor["ay"]), (2026, 12))
        self.assertAlmostEqual(rapor["toplam_tuketim"], 900 / 0.90 + 300 / 0.60)
        self.assertEqual(rapor["tamamlanan_sayisi"], 3)
        self.assertEqual(rapor["atlanan_sayisi"], 1)

    # Raporda tür ve parsel kırılımı doğru olmalı
    def test_aylik_rapor_kirilimlari(self):
        rapor = self.rapor.aylik_su_tuketim_raporu(2026, 12)
        self.assertAlmostEqual(rapor["tur_bazinda"]["damla"], 900 / 0.90)
        self.assertAlmostEqual(rapor["tur_bazinda"]["salma"], 300 / 0.60)
        self.assertEqual(rapor["tur_bazinda"]["yagmurlama"], 0)
        self.assertAlmostEqual(rapor["tarla_bazinda"]["F1"], 900 / 0.90)
        self.assertAlmostEqual(rapor["tarla_bazinda"]["F2"], 300 / 0.60)

    # Başka aylar kendi planlarını raporlamalı
    def test_aylik_rapor_diger_aylar(self):
        kasim = self.rapor.aylik_su_tuketim_raporu(2026, 11)
        self.assertAlmostEqual(kasim["toplam_tuketim"], 100 / 0.90)
        self.assertEqual(kasim["tamamlanan_sayisi"], 1)
        ocak = self.rapor.aylik_su_tuketim_raporu(2027, 1)
        self.assertAlmostEqual(ocak["toplam_tuketim"], 600 / 0.60)

    # Plansız ay boş ama düzenli bir rapor vermeli
    def test_bos_ay_raporu(self):
        rapor = self.rapor.aylik_su_tuketim_raporu(2026, 2)
        self.assertEqual(rapor["toplam_tuketim"], 0)
        self.assertEqual(rapor["tamamlanan_sayisi"], 0)
        self.assertEqual(rapor["tarla_bazinda"], {})
        self.assertEqual(set(rapor["tur_bazinda"]), {"damla", "yagmurlama", "salma"})

    # Ayın ilk ve son günü rapora girmeli, sonraki ayın ilk günü girmemeli
    def test_ay_sinir_gunleri(self):
        islemler = PlanIslemleri()
        planlar = [DamlaSulama("A", "F1", 90, date(2026, 12, 1), 10),
                   DamlaSulama("B", "F1", 90, date(2026, 12, 31), 10),
                   DamlaSulama("C", "F1", 90, date(2027, 1, 1), 10)]
        for plan in planlar:
            islemler.baslat(plan)
            islemler.tamamla(plan)
        rapor = SulamaRaporServisi(SulamaPlaniDeposu(planlar)).aylik_su_tuketim_raporu(2026, 12)
        self.assertEqual(rapor["tamamlanan_sayisi"], 2)

    # Geçersiz yıl ve ay değerleri hata vermeli
    def test_gecersiz_ay_ve_yil_reddedilir(self):
        with self.assertRaises(ValueError):
            self.rapor.aylik_su_tuketim_raporu(2026, 13)
        with self.assertRaises(ValueError):
            self.rapor.aylik_su_tuketim_raporu(2026, 0)
        with self.assertRaises(TypeError):
            self.rapor.aylik_su_tuketim_raporu("2026", 12)
        with self.assertRaises(TypeError):
            self.rapor.aylik_su_tuketim_raporu(2026, "12")

    # Ay aralığı artık yılı doğru hesaplamalı
    def test_ay_araligi(self):
        self.assertEqual(SulamaRaporServisi.ay_araligi(2026, 12), (date(2026, 12, 1), date(2026, 12, 31)))
        self.assertEqual(SulamaRaporServisi.ay_araligi(2028, 2)[1], date(2028, 2, 29))
        self.assertEqual(SulamaRaporServisi.ay_araligi(2027, 2)[1], date(2027, 2, 28))

    # Planların tüketim toplamı her planın kendi formülüyle hesaplanmalı
    def test_planlarin_tuketimi(self):
        toplam = SulamaRaporServisi.planlarin_tuketimi([self.p1, self.p3])
        self.assertAlmostEqual(toplam, 500 / 0.90 + 300 / 0.60)
        self.assertEqual(SulamaRaporServisi.planlarin_tuketimi([]), 0)

    # Depo yerine başka nesne verilince servis kurulamamalı
    def test_gecersiz_depo_reddedilir(self):
        with self.assertRaises(TypeError):
            SulamaRaporServisi([])


if __name__ == "__main__":
    unittest.main()