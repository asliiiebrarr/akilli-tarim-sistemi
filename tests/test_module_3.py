import unittest

from app.modules.module_3.base import HasatTemel
from app.modules.module_3.implementations import (
    TahilHasat, SebzeHasat, MeyveHasat, HasatServisi, GecersizDurumGecisiHatasi,
)
from app.modules.module_3.repository import HasatVeriDeposu, KayitBulunamadiHatasi

DUSUK, ORTA, YUKSEK = HasatTemel.GECERLI_KALITELER


# Hasat kaydı oluşturma ve doğrulama testleri
class HasatKaydiTesti(unittest.TestCase):
    def test_tahil_hasati_olusturma(self):
        hasat = TahilHasat(1, 1, "buğday", 500, YUKSEK, 12)
        self.assertEqual(hasat.urun_adi, "buğday")
        self.assertEqual(hasat.miktar_kg, 500)
        self.assertEqual(hasat.durum, HasatServisi.KAYDEDILDI)

    def test_gecersiz_miktar_reddedilir(self):
        with self.assertRaises(ValueError):
            TahilHasat(1, 1, "buğday", 0, YUKSEK, 12)
        with self.assertRaises(ValueError):
            TahilHasat(1, 1, "buğday", -5, YUKSEK, 12)

    def test_gecersiz_kalite_reddedilir(self):
        with self.assertRaises(ValueError):
            SebzeHasat(1, 1, "domates", 100, "uydurma", 10)

    def test_bos_urun_adi_reddedilir(self):
        with self.assertRaises(ValueError):
            SebzeHasat(1, 1, "  ", 100, ORTA, 10)

    def test_gecersiz_nem_orani_reddedilir(self):
        with self.assertRaises(ValueError):
            TahilHasat(1, 1, "arpa", 100, ORTA, 150)

    def test_gecersiz_kalibre_reddedilir(self):
        with self.assertRaises(ValueError):
            MeyveHasat(1, 1, "elma", 100, ORTA, "dev")

    def test_soyut_sinif_dogrudan_olusturulamaz(self):
        with self.assertRaises(TypeError):
            HasatTemel(1, 1, "buğday", 100, ORTA)

    def test_kimlik_degistirilemez(self):
        hasat = TahilHasat(1, 1, "buğday", 500, YUKSEK, 12)
        with self.assertRaises(AttributeError):
            hasat.hasat_id = 5

    def test_raf_omru_her_turde_farkli_hesaplanir(self):
        self.assertEqual(TahilHasat(1, 1, "buğday", 100, ORTA, 12).raf_omru_gun_hesapla(), 365)
        self.assertEqual(TahilHasat(2, 1, "buğday", 100, ORTA, 20).raf_omru_gun_hesapla(), 90)
        self.assertEqual(SebzeHasat(3, 1, "domates", 100, ORTA, 10).raf_omru_gun_hesapla(), 10)
        self.assertEqual(SebzeHasat(4, 1, "domates", 100, DUSUK, 10).raf_omru_gun_hesapla(), 5)
        self.assertEqual(MeyveHasat(5, 1, "elma", 100, ORTA, "buyuk").raf_omru_gun_hesapla(), 40)

    def test_aciklama_her_turde_farkli_olusur(self):
        self.assertIn("Tahıl", TahilHasat(1, 1, "buğday", 100, ORTA, 12).aciklama_olustur())
        self.assertIn("Sebze", SebzeHasat(2, 1, "domates", 100, ORTA, 10).aciklama_olustur())
        self.assertIn("Meyve", MeyveHasat(3, 1, "elma", 100, ORTA, "orta").aciklama_olustur())


# Depo miktarı ve rapor hesap testleri
class DepoMiktariTesti(unittest.TestCase):
    def setUp(self):
        self.servis = HasatServisi.bos_servis_olustur()
        self.servis.hasat_kaydi_olustur(TahilHasat(1, 1, "buğday", 500, YUKSEK, 12))
        self.servis.hasat_kaydi_olustur(SebzeHasat(2, 2, "domates", 200, ORTA, 10))
        self.servis.hasat_kaydi_olustur(SebzeHasat(3, 2, "domates", 150, DUSUK, 10))

    def test_depoya_alinmayan_urun_toplama_girmez(self):
        self.assertEqual(self.servis.depodaki_toplam_miktar(), 0)

    def test_depodaki_toplam_miktar(self):
        self.servis.depoya_al(1)
        self.servis.depoya_al(2)
        self.assertEqual(self.servis.depodaki_toplam_miktar(), 700)

    def test_urune_gore_toplam_miktar(self):
        self.servis.depoya_al(2)
        self.servis.depoya_al(3)
        self.assertEqual(self.servis.depodaki_toplam_miktar("Domates"), 350)
        self.assertEqual(self.servis.depodaki_toplam_miktar("buğday"), 0)

    def test_kaliteye_gore_listeleme(self):
        self.assertEqual(len(self.servis.kaliteye_gore_listele(DUSUK)), 1)
        self.assertEqual(len(self.servis.kaliteye_gore_listele(ORTA)), 1)

    def test_gecersiz_kalite_ile_listeleme_hata_verir(self):
        with self.assertRaises(ValueError):
            self.servis.kaliteye_gore_listele("uydurma")

    def test_parsele_gore_verim_raporu(self):
        rapor = self.servis.parsele_gore_verim_raporu(2)
        self.assertEqual(rapor["kayit_sayisi"], 2)
        self.assertEqual(rapor["toplam_kg"], 350)
        self.assertEqual(rapor["urunler"], {"domates": 350})

    def test_bos_parsel_raporu(self):
        rapor = self.servis.parsele_gore_verim_raporu(99)
        self.assertEqual(rapor["kayit_sayisi"], 0)
        self.assertEqual(rapor["toplam_kg"], 0)

    def test_verim_hesaplama(self):
        self.assertEqual(HasatServisi.verim_hesapla(300, 10), 30)

    def test_sifir_alanla_verim_hesaplanamaz(self):
        with self.assertRaises(ValueError):
            HasatServisi.verim_hesapla(300, 0)

    def test_raf_omru_raporu_kisadan_uzuna_siralanir(self):
        self.servis.depoya_al(1)
        self.servis.depoya_al(2)
        gunler = [gun for _, gun in self.servis.raf_omru_raporu()]
        self.assertEqual(gunler, sorted(gunler))


# Bozulma ve durum geçişi testleri
class BozulmaDurumuTesti(unittest.TestCase):
    def setUp(self):
        self.servis = HasatServisi.bos_servis_olustur()
        self.servis.hasat_kaydi_olustur(SebzeHasat(1, 1, "domates", 200, ORTA, 10))

    def test_kayit_bozuldu_olarak_isaretlenir(self):
        hasat = self.servis.bozuldu_isaretle(1)
        self.assertEqual(hasat.durum, HasatServisi.BOZULDU)

    def test_bozulan_urun_depoya_alinamaz(self):
        self.servis.bozuldu_isaretle(1)
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.depoya_al(1)

    def test_bozulan_urun_depo_miktarindan_dusulur(self):
        self.servis.depoya_al(1)
        self.assertEqual(self.servis.depodaki_toplam_miktar(), 200)
        self.servis.bozuldu_isaretle(1)
        self.assertEqual(self.servis.depodaki_toplam_miktar(), 0)

    def test_olmayan_kayit_bozuldu_isaretlenemez(self):
        with self.assertRaises(KayitBulunamadiHatasi):
            self.servis.bozuldu_isaretle(99)

    def test_gecis_tablosu(self):
        self.assertTrue(HasatServisi.gecis_izinli_mi(HasatServisi.KAYDEDILDI, HasatServisi.DEPODA))
        self.assertTrue(HasatServisi.gecis_izinli_mi(HasatServisi.DEPODA, HasatServisi.SATILDI))
        self.assertFalse(HasatServisi.gecis_izinli_mi(HasatServisi.SATILDI, HasatServisi.DEPODA))
        self.assertFalse(HasatServisi.gecis_izinli_mi(HasatServisi.BOZULDU, HasatServisi.DEPODA))
        self.assertFalse(HasatServisi.gecis_izinli_mi(HasatServisi.KAYDEDILDI, HasatServisi.SATILDI))

    def test_bos_servis_olusturma(self):
        servis = HasatServisi.bos_servis_olustur()
        self.assertEqual(servis.depodaki_toplam_miktar(), 0)


# Veri deposu testleri
class RepositoryTesti(unittest.TestCase):
    def setUp(self):
        self.hasatlar = [
            TahilHasat(1, 1, "buğday", 500, YUKSEK, 12),
            SebzeHasat(2, 2, "domates", 200, ORTA, 10),
            MeyveHasat(3, 3, "elma", 300, ORTA, "buyuk"),
        ]
        self.depo = HasatVeriDeposu.listeden_olustur(self.hasatlar)

    def test_listeden_olusturma(self):
        self.assertEqual(len(self.depo), 3)

    def test_kayit_ekleme(self):
        self.depo.ekle(SebzeHasat(4, 2, "biber", 50, ORTA, 7))
        self.assertEqual(len(self.depo), 4)

    def test_ayni_id_eklenemez(self):
        with self.assertRaises(ValueError):
            self.depo.ekle(self.hasatlar[0])

    def test_hasat_olmayan_nesne_eklenemez(self):
        with self.assertRaises(TypeError):
            self.depo.ekle("hasat degil")

    def test_kayit_silme(self):
        silinen = self.depo.sil(2)
        self.assertEqual(silinen.urun_adi, "domates")
        self.assertEqual(len(self.depo), 2)

    def test_olmayan_kayit_silinemez(self):
        with self.assertRaises(KayitBulunamadiHatasi):
            self.depo.sil(99)

    def test_id_ile_bulma(self):
        self.assertEqual(self.depo.id_ile_bul(3).urun_adi, "elma")

    def test_olmayan_id_bulunamaz(self):
        with self.assertRaises(KayitBulunamadiHatasi):
            self.depo.id_ile_bul(99)

    def test_urune_gore_filtreleme(self):
        self.assertEqual(len(self.depo.urune_gore_filtrele("DOMATES")), 1)
        self.assertEqual(self.depo.urune_gore_filtrele("muz"), [])

    def test_duruma_gore_filtreleme(self):
        self.assertEqual(len(self.depo.duruma_gore_filtrele(HasatServisi.KAYDEDILDI)), 3)
        self.assertEqual(self.depo.duruma_gore_filtrele(HasatServisi.SATILDI), [])

    def test_kaliteye_gore_filtreleme(self):
        self.assertEqual(len(self.depo.kaliteye_gore_filtrele(ORTA)), 2)

    def test_hepsini_getirme(self):
        self.assertEqual(len(self.depo.hepsini_getir()), 3)
     
     # Depodan çıkış testleri
class DepodanCikisTesti(unittest.TestCase):
    def setUp(self):
        self.servis = HasatServisi.bos_servis_olustur()
        self.servis.hasat_kaydi_olustur(TahilHasat(1, 1, "buğday", 500, YUKSEK, 12))
        self.servis.depoya_al(1)

    def test_kismi_cikis_miktari_dusurur(self):
        self.servis.depodan_cikar(1, 200)
        self.assertEqual(self.servis.depodaki_toplam_miktar(), 300)

    def test_tamami_cikarsa_satildi_olur(self):
        hasat = self.servis.depodan_cikar(1, 500)
        self.assertEqual(hasat.durum, HasatServisi.SATILDI)
        self.assertEqual(self.servis.depodaki_toplam_miktar(), 0)

    def test_fazla_cikis_reddedilir(self):
        with self.assertRaises(ValueError):
            self.servis.depodan_cikar(1, 501)

    def test_sifir_veya_negatif_cikis_reddedilir(self):
        with self.assertRaises(ValueError):
            self.servis.depodan_cikar(1, 0)

    def test_depoda_olmayan_urun_cikarilamaz(self):
        self.servis.hasat_kaydi_olustur(SebzeHasat(2, 1, "domates", 100, ORTA, 10))
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.depodan_cikar(2, 50)   

if __name__ == "__main__":
    unittest.main()