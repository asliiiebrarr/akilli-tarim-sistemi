import json
import os
import tempfile
import unittest

from app.modules.module_1.exceptions import GecersizAlanHatasi
from app.modules.module_1.implementations import ParselServisi, SeraParseli
from app.modules.module_1.repository import ParselDeposu


# Hatalı veri ve dosya testleri
class HataTesti(unittest.TestCase):
    # Her testte geçici klasör hazırlanır
    def setUp(self):
        self.klasor = tempfile.TemporaryDirectory()

    # Geçici klasör temizlenir
    def tearDown(self):
        self.klasor.cleanup()

    # Bozuk JSON dosyası hata verir
    def test_bozuk_json(self):
        yol = os.path.join(self.klasor.name, "bozuk.json")
        with open(yol, "w", encoding="utf-8") as dosya:
            dosya.write("{bozuk")
        with self.assertRaises(json.JSONDecodeError):
            ParselDeposu.json_oku(yol)

    # Eksik anahtarlı sözlük hata verir
    def test_eksik_anahtar(self):
        with self.assertRaises(KeyError):
            ParselServisi.sozlukten_parsel({"tur": "tahil", "parsel_id": 1})

    # Tür anahtarı olmayan sözlük reddedilir
    def test_tursuz_sozluk(self):
        with self.assertRaises(ValueError):
            ParselServisi.sozlukten_parsel({"parsel_id": 1})

    # Listede tekrar eden kimlik reddedilir
    def test_tekrar_kimlik(self):
        veri = {"tur": "tahil", "parsel_id": 1, "ad": "a", "alan_dekar": 5, "toprak_turu": "kil", "ozel_deger": "arpa"}
        with self.assertRaises(ValueError):
            ParselServisi.listeden_kur(ParselDeposu(), [veri, dict(veri)])

    # Listedeki geçersiz alan kurulumu durdurur
    def test_listede_gecersiz_alan(self):
        veri = {"tur": "tahil", "parsel_id": 1, "ad": "a", "alan_dekar": -5, "toprak_turu": "kil", "ozel_deger": "arpa"}
        with self.assertRaises(GecersizAlanHatasi):
            ParselServisi.listeden_kur(ParselDeposu(), [veri])

    # Sera sıcaklığı sınır değerleri kabul edilir
    def test_sera_sinir_degerleri(self):
        self.assertEqual(SeraParseli(1, "a", 5, "kil", 5).sera_sicakligi, 5)
        self.assertEqual(SeraParseli(2, "a", 5, "kil", 45).sera_sicakligi, 45)

    # Sera 30 derecede su artışı yoktur
    def test_sera_otuz_derece(self):
        self.assertEqual(SeraParseli(1, "a", 5, "kil", 30).su_ihtiyaci_litre(), 200000)

    # Boş depo JSON'a kaydedilip yüklenebilir
    def test_bos_depo_json(self):
        yol = os.path.join(self.klasor.name, "bos.json")
        ParselServisi(ParselDeposu()).json_kaydet(yol)
        yeni = ParselServisi.json_yukle(ParselDeposu(), yol)
        self.assertEqual(len(yeni._depo), 0)

    # Kaydedilen JSON okunabilir yapıdadır
    def test_json_icerigi(self):
        yol = os.path.join(self.klasor.name, "p.json")
        veri = {"tur": "sera", "parsel_id": 1, "ad": "S", "alan_dekar": 2, "toprak_turu": "kil", "ozel_deger": 25}
        ParselServisi.listeden_kur(ParselDeposu(), [veri]).json_kaydet(yol)
        icerik = ParselDeposu.json_oku(yol)
        self.assertEqual(icerik[0]["tur"], "sera")
        self.assertEqual(icerik[0]["ozel_deger"], 25)


if __name__ == "__main__":
    unittest.main()