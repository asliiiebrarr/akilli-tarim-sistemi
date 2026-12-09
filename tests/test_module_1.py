import unittest

from app.modules.module_1.base import ParselTabani
from app.modules.module_1.exceptions import (
    GecersizAlanHatasi,
    GecersizDurumGecisiHatasi,
    ParselBulunamadiHatasi,
)
from app.modules.module_1.implementations import (
    MeyveBahcesiParseli,
    ParselServisi,
    SebzeParseli,
    TahilParseli,
)
from app.modules.module_1.repository import ParselDeposu


# Parsel oluşturma testleri
class ParselOlusturmaTesti(unittest.TestCase):
    # Tahıl parseli doğru alanlarla oluşur
    def test_tahil_parseli_olusur(self):
        p = TahilParseli(1, "Kuzey", 10, "Kil", "Buğday")
        self.assertEqual(p.parsel_id, 1)
        self.assertEqual(p.ad, "Kuzey")
        self.assertEqual(p.alan_dekar, 10)
        self.assertEqual(p.toprak_turu, "kil")
        self.assertEqual(p.tahil_turu, "buğday")
        self.assertEqual(p.durum, "bos")
        self.assertIsNone(p.urun_adi)

    # Soyut sınıftan nesne üretilemez
    def test_soyut_sinif_uretilemez(self):
        with self.assertRaises(TypeError):
            ParselTabani(1, "a", 5, "kil")

    # Başlangıç durumu geçerli olmalı
    def test_gecersiz_baslangic_durumu(self):
        with self.assertRaises(GecersizDurumGecisiHatasi):
            TahilParseli(1, "a", 5, "kil", "arpa", durum="kurumus")

    # Boş toprak türü reddedilir
    def test_bos_toprak_turu(self):
        with self.assertRaises(ValueError):
            TahilParseli(1, "a", 5, "  ", "arpa")

    # Sebze sulama sıklığı pozitif olmalı
    def test_gecersiz_sulama_sikligi(self):
        with self.assertRaises(ValueError):
            SebzeParseli(1, "a", 5, "kil", 0)

    # Ağaç sayısı pozitif olmalı
    def test_gecersiz_agac_sayisi(self):
        with self.assertRaises(ValueError):
            MeyveBahcesiParseli(1, "a", 5, "kil", -3)

    # Tahıl türü boş olamaz
    def test_bos_tahil_turu(self):
        with self.assertRaises(ValueError):
            TahilParseli(1, "a", 5, "kil", "")

    # Parsel kimliği dışarıdan değiştirilemez
    def test_parsel_id_salt_okunur(self):
        p = TahilParseli(1, "a", 5, "kil", "arpa")
        with self.assertRaises(AttributeError):
            p.parsel_id = 5

    # __str__ sınıf adını içerir
    def test_str_sinif_adi_icerir(self):
        p = SebzeParseli(2, "Sera", 5, "tın", 3)
        self.assertIn("SebzeParseli", str(p))
        self.assertIn("Sera", str(p))


# Geçersiz alan testleri
class GecersizAlanTesti(unittest.TestCase):
    # Sıfır alan reddedilir
    def test_sifir_alan(self):
        with self.assertRaises(GecersizAlanHatasi):
            TahilParseli(1, "a", 0, "kil", "arpa")

    # Negatif alan reddedilir
    def test_negatif_alan(self):
        with self.assertRaises(GecersizAlanHatasi):
            TahilParseli(1, "a", -5, "kil", "arpa")

    # Sayı olmayan alan reddedilir
    def test_metin_alan(self):
        with self.assertRaises(GecersizAlanHatasi):
            TahilParseli(1, "a", "on", "kil", "arpa")

    # Setter geçersiz alanı reddeder ve eski değeri korur
    def test_setter_eski_degeri_korur(self):
        p = TahilParseli(1, "a", 10, "kil", "arpa")
        with self.assertRaises(GecersizAlanHatasi):
            p.alan_dekar = -1
        self.assertEqual(p.alan_dekar, 10)

    # Setter geçerli alanı kabul eder
    def test_setter_gecerli_alan(self):
        p = TahilParseli(1, "a", 10, "kil", "arpa")
        p.alan_dekar = 25
        self.assertEqual(p.alan_dekar, 25)

    # Statik doğrulama metodu değeri geri verir
    def test_alan_dogrula_statik(self):
        self.assertEqual(ParselTabani.alan_dogrula(7), 7)

    # Dekar hektar dönüşümü
    def test_dekar_hektar(self):
        self.assertEqual(ParselTabani.dekar_hektar(25), 2.5)


# Durum geçişi testleri
class DurumGecisiTesti(unittest.TestCase):
    # Her testte yeni boş parsel hazırlanır
    def setUp(self):
        self.p = TahilParseli(1, "Kuzey", 10, "kil", "buğday")

    # Tam geçiş zinciri çalışır
    def test_tam_gecis_zinciri(self):
        for durum in ("ekili", "buyuyor", "hasada_hazir", "bos"):
            self.p.durum = durum
            self.assertEqual(self.p.durum, durum)

    # Atlamalı geçiş reddedilir
    def test_atlamali_gecis(self):
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.p.durum = "hasada_hazir"

    # Bilinmeyen durum reddedilir
    def test_bilinmeyen_durum(self):
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.p.durum = "kurumus"

    # Geri geçiş reddedilir
    def test_geri_gecis(self):
        self.p.durum = "ekili"
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.p.durum = "bos"

    # Ekim yapınca durum ve ürün güncellenir
    def test_ekim_yap(self):
        self.p.ekim_yap("Buğday")
        self.assertEqual(self.p.durum, "ekili")
        self.assertEqual(self.p.urun_adi, "Buğday")

    # Boş ürün adıyla ekim yapılamaz
    def test_ekim_bos_urun(self):
        with self.assertRaises(ValueError):
            self.p.ekim_yap("  ")
        self.assertEqual(self.p.durum, "bos")

    # Dolu parsele tekrar ekim yapılamaz, ürün değişmez
    def test_dolu_parsele_ekim(self):
        self.p.ekim_yap("Buğday")
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.p.ekim_yap("Arpa")
        self.assertEqual(self.p.urun_adi, "Buğday")

    # Hasada hazır kontrolü
    def test_hasada_hazir_mi(self):
        self.assertFalse(self.p.hasada_hazir_mi())
        self.p.ekim_yap("Buğday")
        self.p.durum = "buyuyor"
        self.p.durum = "hasada_hazir"
        self.assertTrue(self.p.hasada_hazir_mi())

    # Temizleme parseli boşaltır
    def test_temizle(self):
        self.p.ekim_yap("Buğday")
        self.p.durum = "buyuyor"
        self.p.durum = "hasada_hazir"
        self.p.temizle()
        self.assertEqual(self.p.durum, "bos")
        self.assertIsNone(self.p.urun_adi)

    # Hasada hazır değilken temizlenemez
    def test_temizle_hazir_degilken(self):
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.p.temizle()


# Çok biçimlilik: aynı metot, farklı sonuç
class AltSinifHesapTesti(unittest.TestCase):
    # Tahıl hesapları
    def test_tahil(self):
        p = TahilParseli(1, "a", 10, "kil", "buğday")
        self.assertEqual(p.buyume_suresi_gun(), 180)
        self.assertEqual(p.tahmini_verim_kg(), 4000)
        self.assertEqual(p.su_ihtiyaci_litre(), 2500000)

    # Sebze hesapları
    def test_sebze(self):
        p = SebzeParseli(2, "b", 5, "tın", 3)
        self.assertEqual(p.buyume_suresi_gun(), 90)
        self.assertEqual(p.tahmini_verim_kg(), 15000)
        self.assertEqual(p.su_ihtiyaci_litre(), 3000000)

    # Sulama sıklığı arttıkça su azalır
    def test_sebze_sulama_sikligi_etkisi(self):
        sik = SebzeParseli(2, "b", 5, "tın", 3)
        seyrek = SebzeParseli(3, "c", 5, "tın", 6)
        self.assertGreater(sik.su_ihtiyaci_litre(), seyrek.su_ihtiyaci_litre())

    # Meyve bahçesi hesapları
    def test_meyve(self):
        p = MeyveBahcesiParseli(3, "c", 8, "kil", 100)
        self.assertEqual(p.buyume_suresi_gun(), 365)
        self.assertEqual(p.tahmini_verim_kg(), 4000)
        self.assertEqual(p.su_ihtiyaci_litre(), 1500000)

    # Üç tür aynı metotla farklı sonuç verir
    def test_cok_bicimlilik(self):
        parseller = [
            TahilParseli(1, "a", 10, "kil", "buğday"),
            SebzeParseli(2, "b", 10, "kil", 3),
            MeyveBahcesiParseli(3, "c", 10, "kil", 250),
        ]
        sonuclar = {p.tahmini_verim_kg() for p in parseller}
        self.assertEqual(len(sonuclar), 3)


# Repository testleri
class DepoTesti(unittest.TestCase):
    # Her testte üç parselli depo hazırlanır
    def setUp(self):
        self.depo = ParselDeposu()
        self.depo.ekle(TahilParseli(1, "Kuzey", 10, "Kil", "buğday"))
        self.depo.ekle(SebzeParseli(2, "Sera", 5, "Tın", 3))
        self.depo.ekle(MeyveBahcesiParseli(3, "Bahçe", 8, "Kil", 100))

    # Ekleme sayıyı artırır
    def test_ekle(self):
        self.assertEqual(len(self.depo), 3)

    # Aynı kimlik reddedilir
    def test_ayni_kimlik(self):
        with self.assertRaises(ValueError):
            self.depo.ekle(TahilParseli(1, "Kopya", 5, "kil", "arpa"))
        self.assertEqual(len(self.depo), 3)

    # Kimlikle bulma
    def test_bul(self):
        self.assertEqual(self.depo.bul(2).ad, "Sera")

    # Olmayan kimlik hata verir
    def test_bul_yok(self):
        with self.assertRaises(ParselBulunamadiHatasi):
            self.depo.bul(99)

    # Silme
    def test_sil(self):
        self.depo.sil(2)
        self.assertEqual(len(self.depo), 2)
        with self.assertRaises(ParselBulunamadiHatasi):
            self.depo.bul(2)

    # Olmayan parsel silinemez
    def test_sil_yok(self):
        with self.assertRaises(ParselBulunamadiHatasi):
            self.depo.sil(99)

    # Tümünü getirme
    def test_tumunu_getir(self):
        self.assertEqual(len(self.depo.tumunu_getir()), 3)

    # Duruma göre filtre
    def test_duruma_gore_filtre(self):
        self.depo.bul(1).durum = "ekili"
        self.assertEqual([p.ad for p in self.depo.duruma_gore_filtrele("ekili")], ["Kuzey"])
        self.assertEqual(len(self.depo.duruma_gore_filtrele("bos")), 2)

    # Toprak türüne göre filtre, büyük küçük harf fark etmez
    def test_toprak_turune_gore_filtre(self):
        adlar = [p.ad for p in self.depo.toprak_turune_gore_filtrele("KIL")]
        self.assertEqual(adlar, ["Kuzey", "Bahçe"])

    # Eşleşme yoksa boş liste döner
    def test_filtre_bos_sonuc(self):
        self.assertEqual(self.depo.toprak_turune_gore_filtrele("kum"), [])


# Servis testleri
class ServisTesti(unittest.TestCase):
    # Her testte hazır servis kurulur
    def setUp(self):
        veriler = [
            {"tur": "tahil", "parsel_id": 1, "ad": "Kuzey", "alan_dekar": 10, "toprak_turu": "Kil", "ozel_deger": "Buğday"},
            {"tur": "sebze", "parsel_id": 2, "ad": "Sera", "alan_dekar": 5, "toprak_turu": "Tın", "ozel_deger": 3},
            {"tur": "meyve", "parsel_id": 3, "ad": "Bahçe", "alan_dekar": 8, "toprak_turu": "Kil", "ozel_deger": 100},
        ]
        self.servis = ParselServisi.listeden_kur(ParselDeposu(), veriler)

    # Listeden kurulum üç parsel üretir
    def test_listeden_kur(self):
        self.assertEqual(len(self.servis._depo), 3)

    # Sözlükten doğru tür üretilir
    def test_sozlukten_tur(self):
        self.assertIsInstance(self.servis._depo.bul(1), TahilParseli)
        self.assertIsInstance(self.servis._depo.bul(2), SebzeParseli)
        self.assertIsInstance(self.servis._depo.bul(3), MeyveBahcesiParseli)

    # Bilinmeyen tür reddedilir
    def test_bilinmeyen_tur(self):
        with self.assertRaises(ValueError):
            ParselServisi.sozlukten_parsel({"tur": "bilinmeyen"})

    # Ürün ekme
    def test_urun_ek(self):
        p = self.servis.urun_ek(1, "Buğday")
        self.assertEqual(p.durum, "ekili")

    # Olmayan parsele ürün eklenemez
    def test_urun_ek_yok(self):
        with self.assertRaises(ParselBulunamadiHatasi):
            self.servis.urun_ek(99, "Arpa")

    # Durum güncelleme
    def test_durum_guncelle(self):
        self.servis.urun_ek(1, "Buğday")
        self.assertEqual(self.servis.durum_guncelle(1, "buyuyor").durum, "buyuyor")

    # Ürüne göre listeleme
    def test_urune_gore_listele(self):
        self.servis.urun_ek(1, "Buğday")
        self.servis.urun_ek(2, "Domates")
        self.assertEqual([p.ad for p in self.servis.urune_gore_listele("buğday")], ["Kuzey"])

    # Toplam ekili alan
    def test_toplam_ekili_alan(self):
        self.assertEqual(self.servis.toplam_ekili_alan(), 0)
        self.servis.urun_ek(1, "Buğday")
        self.servis.urun_ek(2, "Domates")
        self.assertEqual(self.servis.toplam_ekili_alan(), 15)

    # Hasada hazır listesi
    def test_hasada_hazir_parseller(self):
        self.servis.urun_ek(1, "Buğday")
        self.servis.durum_guncelle(1, "buyuyor")
        self.servis.durum_guncelle(1, "hasada_hazir")
        self.assertEqual([p.ad for p in self.servis.hasada_hazir_parseller()], ["Kuzey"])

    # Ekili mi sorgusu
    def test_ekili_mi(self):
        self.assertFalse(self.servis.ekili_mi(1))
        self.servis.urun_ek(1, "Buğday")
        self.assertTrue(self.servis.ekili_mi(1))

    # Parsel boşaltma
    def test_parseli_bosalt(self):
        self.servis.urun_ek(1, "Buğday")
        self.servis.durum_guncelle(1, "buyuyor")
        self.servis.durum_guncelle(1, "hasada_hazir")
        self.servis.parseli_bosalt(1)
        self.assertFalse(self.servis.ekili_mi(1))

    # Hazır olmayan parsel boşaltılamaz
    def test_bosaltma_hazir_degil(self):
        self.servis.urun_ek(2, "Domates")
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.parseli_bosalt(2)

    # Toplam su ihtiyacı
    def test_toplam_su(self):
        self.assertEqual(self.servis.toplam_su_ihtiyaci(), 7000000)


if __name__ == "__main__":
    unittest.main()