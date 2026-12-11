import unittest
from datetime import date

from app.modules.module_2.base import SulamaPlaniTaban
from app.modules.module_2.hatalar import BilinmeyenSulamaTuruHatasi, GecersizDurumGecisiHatasi, SulamaHatasi
from app.modules.module_2.implementations import DamlaSulama, SalmaSulama
from app.modules.module_2.plan_islemleri import PlanIslemleri
from app.modules.module_2.raporlama import SulamaRaporServisi
from app.modules.module_2.repository import MukerrerPlanHatasi, PlanBulunamadiHatasi, SulamaPlaniDeposu
from app.modules.module_2.servis import BosParselHatasi, SulamaServisi


# Modülün yapısal kurallarını (soyutlama, kalıtım, kapsülleme) test eder
class TestModulYapisi(unittest.TestCase):
    # Taban sınıfın tam olarak iki soyut metodu olmalı
    def test_soyut_metotlar(self):
        beklenen = frozenset({"su_tuketimini_hesapla", "sure_dakika_hesapla"})
        self.assertEqual(SulamaPlaniTaban.__abstractmethods__, beklenen)

    # Üç alt sınıf da tabandan türemeli ve soyut metodu kalmamalı
    def test_alt_siniflar_somut(self):
        for sinif in PlanIslemleri.TUR_SINIFLARI.values():
            self.assertTrue(issubclass(sinif, SulamaPlaniTaban))
            self.assertEqual(sinif.__abstractmethods__, frozenset())

    # Her durumun geçiş kuralı tanımlı olmalı ve hedefler geçerli durum olmalı
    def test_gecis_tablosu_tutarli(self):
        durumlar = set(SulamaPlaniTaban.GECERLI_DURUMLAR)
        self.assertEqual(set(PlanIslemleri.GECERLI_GECISLER), durumlar)
        for hedefler in PlanIslemleri.GECERLI_GECISLER.values():
            self.assertTrue(set(hedefler) <= durumlar)

    # Özellikler iç alanlarda saklanmalı
    def test_ozellikler_ic_alanlarda_saklanir(self):
        plan = DamlaSulama("P1", "F1", 500, date(2026, 12, 10), 10)
        for ad in ("_plan_kimligi", "_tarla_kimligi", "_su_litreleri", "_sulama_tarihi", "_durum", "_damlatici_sayisi"):
            self.assertIn(ad, vars(plan))

    # Bütün özel hatalar ortak hata sınıfından türemeli
    def test_hata_hiyerarsisi(self):
        for hata_sinifi in (GecersizDurumGecisiHatasi, BilinmeyenSulamaTuruHatasi,
                            PlanBulunamadiHatasi, MukerrerPlanHatasi, BosParselHatasi):
            self.assertTrue(issubclass(hata_sinifi, SulamaHatasi))
        self.assertTrue(issubclass(SulamaHatasi, Exception))


# Depodaki kimlik yönetimini ek senaryolarla test eder
class TestDepoEkSenaryolar(unittest.TestCase):
    # Silinen kimlik başka bir planla yeniden kullanılabilmeli
    def test_silinen_kimlik_yeniden_eklenebilir(self):
        depo = SulamaPlaniDeposu([DamlaSulama("P1", "F1", 100, date(2026, 12, 10), 5)])
        depo.sil("P1")
        depo.ekle(SalmaSulama("P1", "F2", 200, date(2026, 12, 11), 5))
        self.assertIsInstance(depo.kimlige_gore_bul("P1"), SalmaSulama)
        self.assertEqual(len(depo), 1)

    # Planlar eklenme sırasıyla listelenmeli
    def test_liste_ekleme_sirasini_korur(self):
        planlar = [DamlaSulama(f"P{n}", "F1", 100, date(2026, 12, 10), 5) for n in (3, 1, 2)]
        depo = SulamaPlaniDeposu(planlar)
        self.assertEqual([plan.plan_kimligi for plan in depo.tumunu_listele()], ["P3", "P1", "P2"])


# Servisin dışarıdan verilen bağımlılıklarla çalışmasını test eder
class TestServisEkSenaryolar(unittest.TestCase):
    # Parsel bilgisini dışarıdan veren sözlüğü ve boş bir depoyu hazırlar
    def setUp(self):
        self.tarlalar = {"F1": "ekili", "F2": "bos"}
        self.depo = SulamaPlaniDeposu()
        self.tarih = date(2026, 12, 10)

    # Boş parsel durumu dışarıdan verilen değere göre belirlenmeli
    def test_ozel_bos_durum(self):
        servis = SulamaServisi(self.depo, self.tarlalar.get, bos_durum="bos")
        servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 10)
        with self.assertRaises(BosParselHatasi):
            servis.plan_olustur("damla", "P2", "F2", 500, self.tarih, 10)

    # Dışarıdan verilen işlem nesnesi servis tarafından kullanılmalı
    def test_disaridan_islem_nesnesi(self):
        # Başlatma çağrılarını sayan işlem sınıfı
        class SayacliIslemler(PlanIslemleri):
            sayac = 0

            # Sayacı artırıp asıl başlatmayı yapar
            def baslat(self, plan):
                self.sayac += 1
                super().baslat(plan)

        islemler = SayacliIslemler()
        servis = SulamaServisi(self.depo, self.tarlalar.get, islemler=islemler)
        servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 10)
        servis.sulamayi_baslat("P1")
        self.assertEqual(islemler.sayac, 1)

    # Aynı yağışlı gün ikinci kez işlenince bir şey atlanmamalı
    def test_yagisli_gun_iki_kez_islenir(self):
        servis = SulamaServisi(self.depo, self.tarlalar.get)
        servis.plan_olustur("salma", "P1", "F1", 300, self.tarih, 10)
        self.assertEqual(len(servis.yagisli_gunu_isle(self.tarih, 20)), 1)
        self.assertEqual(servis.yagisli_gunu_isle(self.tarih, 20), [])

    # Atlanan plan sonradan başlatılamamalı
    def test_atlanan_plan_baslatilamaz(self):
        servis = SulamaServisi(self.depo, self.tarlalar.get)
        servis.plan_olustur("damla", "P1", "F1", 500, self.tarih, 10)
        servis.sulamayi_atla("P1")
        with self.assertRaises(GecersizDurumGecisiHatasi):
            servis.sulamayi_baslat("P1")


# Rapor servisinin güncel duruma göre hesap yaptığını test eder
class TestRaporEkSenaryolar(unittest.TestCase):
    # Boş depo, işlem nesnesi ve rapor servisini hazırlar
    def setUp(self):
        self.islemler = PlanIslemleri()
        self.depo = SulamaPlaniDeposu()
        self.rapor = SulamaRaporServisi(self.depo)

    # Planı baştan sona tamamlar
    def tamamla(self, plan):
        self.islemler.baslat(plan)
        self.islemler.tamamla(plan)

    # Aynı günkü planlar plan kimliğine göre sıralanmalı
    def test_ayni_gun_gecmis_siralamasi(self):
        b = DamlaSulama("B", "F1", 100, date(2026, 12, 10), 5)
        a = SalmaSulama("A", "F1", 100, date(2026, 12, 10), 5)
        self.depo.ekle(b)
        self.depo.ekle(a)
        self.assertEqual(self.rapor.parsel_gecmisi("F1"), [a, b])

    # Rapor, depodaki güncel duruma göre yeniden hesaplanmalı
    def test_rapor_guncel_durumu_okur(self):
        plan = DamlaSulama("P1", "F1", 900, date(2026, 12, 10), 10)
        self.depo.ekle(plan)
        self.assertEqual(self.rapor.aylik_su_tuketim_raporu(2026, 12)["toplam_tuketim"], 0)
        self.tamamla(plan)
        self.assertAlmostEqual(self.rapor.aylik_su_tuketim_raporu(2026, 12)["toplam_tuketim"], 1000)

    # Aynı parseldeki birden fazla plan parsel kırılımında toplanmalı
    def test_parsel_kirilimi_toplar(self):
        for numara, litre in enumerate((100, 200, 300)):
            plan = DamlaSulama(f"P{numara}", "F1", litre, date(2026, 12, 1 + numara), 10)
            self.depo.ekle(plan)
            self.tamamla(plan)
        rapor = self.rapor.aylik_su_tuketim_raporu(2026, 12)
        self.assertAlmostEqual(rapor["tarla_bazinda"]["F1"], 600 / 0.90)
        self.assertEqual(rapor["tamamlanan_sayisi"], 3)

    # Tamamlanmamış planlar yalnızca istenirse tür tüketimine katılmalı
    def test_tum_planlar_dahil_tur_tuketimi(self):
        self.depo.ekle(SalmaSulama("S1", "F1", 300, date(2026, 12, 10), 10))
        self.assertEqual(self.rapor.tum_turlerin_su_tuketimi()["salma"], 0)
        hepsi = self.rapor.tum_turlerin_su_tuketimi(sadece_tamamlananlar=False)
        self.assertAlmostEqual(hepsi["salma"], 500)


if __name__ == "__main__":
    unittest.main()