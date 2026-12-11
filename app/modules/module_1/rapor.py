from app.modules.module_1.base import ParselTabani


# Parsel verilerinden metin raporları üreten sınıf
class ParselRaporu:
    # Raporu, verilen servisin deposuyla çalışacak şekilde kurar
    def __init__(self, servis):
        self._servis = servis

    # Türe göre toplam alanı sözlük olarak verir
    def tur_alanlari(self):
        sonuc = {}
        for p in self._servis._depo.tumunu_getir():
            ad = type(p).__name__
            sonuc[ad] = sonuc.get(ad, 0) + p.alan_dekar
        return sonuc

    # Türe göre toplam tahmini verimi sözlük olarak verir
    def tur_verimleri(self):
        sonuc = {}
        for p in self._servis._depo.tumunu_getir():
            ad = type(p).__name__
            sonuc[ad] = sonuc.get(ad, 0) + p.tahmini_verim_kg()
        return sonuc

    # Türe göre toplam su ihtiyacını sözlük olarak verir
    def tur_su_ihtiyaclari(self):
        sonuc = {}
        for p in self._servis._depo.tumunu_getir():
            ad = type(p).__name__
            sonuc[ad] = sonuc.get(ad, 0) + p.su_ihtiyaci_litre()
        return sonuc

    # Dekar başına ortalama verimi hesaplar, depo boşsa sıfır verir
    def ortalama_verim_dekar(self):
        parseller = self._servis._depo.tumunu_getir()
        toplam_alan = sum(p.alan_dekar for p in parseller)
        if toplam_alan == 0:
            return 0
        return sum(p.tahmini_verim_kg() for p in parseller) / toplam_alan

    # Toplam alanı hektar olarak verir
    def toplam_alan_hektar(self):
        toplam = sum(p.alan_dekar for p in self._servis._depo.tumunu_getir())
        return ParselTabani.dekar_hektar(toplam)

    # Su ihtiyacı en yüksek parseli verir, depo boşsa None döner
    def en_susuz_olmayan_parsel(self):
        parseller = self._servis._depo.tumunu_getir()
        return max(parseller, key=lambda p: p.su_ihtiyaci_litre()) if parseller else None

    # Durum sayılarını okunur metne çevirir
    def durum_raporu(self):
        satirlar = []
        for durum, sayi in self._servis.durum_sayilari().items():
            satirlar.append(f"{durum}: {sayi}")
        return "\n".join(satirlar)

    # Tüm raporları tek metinde toplar
    def ozet_metni(self):
        satirlar = ["PARSEL ÖZET RAPORU"]
        satirlar.append(f"Parsel sayısı: {len(self._servis._depo)}")
        satirlar.append(f"Toplam alan: {self._servis.toplam_ekili_alan()} dekar (ekili)")
        satirlar.append(f"Toplam verim: {self._servis.toplam_verim()} kg")
        satirlar.append(f"Toplam su: {self._servis.toplam_su_ihtiyaci()} litre")
        satirlar.append(self.durum_raporu())
        return "\n".join(satirlar)