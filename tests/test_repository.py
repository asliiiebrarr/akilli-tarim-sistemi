import unittest
from datetime import date

from app.modules.module_2.base import SulamaPlaniTaban
from app.modules.module_2.hatalar import SulamaHatasi
from app.modules.module_2.implementations import DamlaSulama, SalmaSulama, YagmurlamaSulama
from app.modules.module_2.repository import MukerrerPlanHatasi, PlanBulunamadiHatasi, SulamaPlaniDeposu


# Depo işlemlerini farklı türde planlarla test eder
class TestSulamaPlaniDeposu(unittest.TestCase):
    # Her testte dört farklı plan ve dolu bir depo hazırlar
    def setUp(self):
        self.p1 = DamlaSulama("P1", "F1", 500, date(2026, 12, 1), 100)
        self.p2 = YagmurlamaSulama("P2", "F1", 300, date(2026, 12, 3), 8)
        self.p3 = SalmaSulama("P3", "F2", 800, date(2026, 12, 5), 10)
        self.p4 = DamlaSulama("P4", "F2", 400, date(2026, 12, 10), 50)
        self.depo = SulamaPlaniDeposu([self.p1, self.p2, self.p3, self.p4])

    # Dışarıdan verilen planlar depoya girmeli
    def test_baslangic_planlari_depoya_girer(self):
        self.assertEqual(len(self.depo), 4)
        self.assertEqual(len(SulamaPlaniDeposu()), 0)

    # Eklenen plan kimliğiyle bulunabilmeli
    def test_ekle_ve_kimlige_gore_bul(self):
        yeni = SalmaSulama("P5", "F3", 200, date(2026, 12, 12), 6)
        self.depo.ekle(yeni)
        self.assertEqual(len(self.depo), 5)
        self.assertIs(self.depo.kimlige_gore_bul("P5"), yeni)

    # Aynı kimlikle ikinci plan reddedilmeli
    def test_ayni_kimlik_reddedilir(self):
        kopya = DamlaSulama("P1", "F9", 100, date(2026, 12, 2), 10)
        with self.assertRaises(MukerrerPlanHatasi):
            self.depo.ekle(kopya)
        self.assertEqual(len(self.depo), 4)

    # Plan olmayan nesne eklenememeli
    def test_plan_olmayan_nesne_reddedilir(self):
        with self.assertRaises(TypeError):
            self.depo.ekle("P9")

    # Olmayan kimlik aranınca özel hata çıkmalı
    def test_olmayan_kimlik_bulunamaz(self):
        with self.assertRaises(PlanBulunamadiHatasi) as baglam:
            self.depo.kimlige_gore_bul("YOK")
        self.assertEqual(baglam.exception.plan_kimligi, "YOK")
        self.assertIsInstance(baglam.exception, SulamaHatasi)

    # Silinen plan depodan çıkmalı ve silinen plan döndürülmeli
    def test_sil(self):
        silinen = self.depo.sil("P2")
        self.assertIs(silinen, self.p2)
        self.assertEqual(len(self.depo), 3)
        with self.assertRaises(PlanBulunamadiHatasi):
            self.depo.kimlige_gore_bul("P2")

    # Olmayan plan silinmeye çalışılınca hata çıkmalı
    def test_olmayan_plan_silinemez(self):
        with self.assertRaises(PlanBulunamadiHatasi):
            self.depo.sil("YOK")

    # Tarlaya göre filtre yalnızca o tarlanın planlarını vermeli
    def test_tarlaya_gore_filtrele(self):
        self.assertEqual(self.depo.tarlaya_gore_filtrele("F1"), [self.p1, self.p2])
        self.assertEqual(self.depo.tarlaya_gore_filtrele("F2"), [self.p3, self.p4])
        self.assertEqual(self.depo.tarlaya_gore_filtrele("F9"), [])

    # Tarih aralığı başlangıç ve bitişi dahil etmeli, dışarıdakini almamalı
    def test_tarih_araligina_gore_filtrele(self):
        sonuc = self.depo.tarih_araligina_gore_filtrele(date(2026, 12, 3), date(2026, 12, 5))
        self.assertEqual(sonuc, [self.p2, self.p3])
        tek_gun = self.depo.tarih_araligina_gore_filtrele(date(2026, 12, 10), date(2026, 12, 10))
        self.assertEqual(tek_gun, [self.p4])
        self.assertEqual(self.depo.tarih_araligina_gore_filtrele(date(2027, 1, 1), date(2027, 1, 31)), [])

    # Hatalı tarih aralığı hata vermeli
    def test_hatali_tarih_araligi_reddedilir(self):
        with self.assertRaises(ValueError):
            self.depo.tarih_araligina_gore_filtrele(date(2026, 12, 10), date(2026, 12, 1))
        with self.assertRaises(TypeError):
            self.depo.tarih_araligina_gore_filtrele("2026-12-01", date(2026, 12, 10))
        with self.assertRaises(TypeError):
            self.depo.tarih_araligina_gore_filtrele(date(2026, 12, 1), "2026-12-10")

    # Duruma göre filtre durumu değişen planı yakalamalı
    def test_duruma_gore_filtrele(self):
        self.assertEqual(len(self.depo.duruma_gore_filtrele("planlandi")), 4)
        self.p3.durum = "tamamlandi"
        self.assertEqual(self.depo.duruma_gore_filtrele("tamamlandi"), [self.p3])
        self.assertEqual(len(self.depo.duruma_gore_filtrele("planlandi")), 3)
        with self.assertRaises(ValueError):
            self.depo.duruma_gore_filtrele("ucuyor")

    # Türe göre filtre sınıfa bakmalı, taban sınıf hepsini vermeli
    def test_ture_gore_filtrele(self):
        self.assertEqual(self.depo.ture_gore_filtrele(DamlaSulama), [self.p1, self.p4])
        self.assertEqual(self.depo.ture_gore_filtrele(SalmaSulama), [self.p3])
        self.assertEqual(len(self.depo.ture_gore_filtrele(SulamaPlaniTaban)), 4)
        with self.assertRaises(TypeError):
            self.depo.ture_gore_filtrele(str)

    # Döndürülen liste değiştirilse bile depo bozulmamalı
    def test_liste_degisikligi_depoyu_bozmaz(self):
        liste = self.depo.tumunu_listele()
        liste.clear()
        self.assertEqual(len(self.depo), 4)
        self.assertEqual(len(self.depo.tumunu_listele()), 4)

    # Başlangıç listesinde tekrar eden kimlik hata vermeli
    def test_baslangic_listesinde_tekrar_reddedilir(self):
        with self.assertRaises(MukerrerPlanHatasi):
            SulamaPlaniDeposu([self.p1, self.p1])


if __name__ == "__main__":
    unittest.main()