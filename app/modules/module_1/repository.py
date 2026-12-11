import json


from app.modules.module_1.exceptions import ParselBulunamadiHatasi


# Parselleri sözlükte saklayan ve sorgulayan depo sınıfı
class ParselDeposu:
    # Boş bir depo oluşturur
    def __init__(self):
        self._parseller = {}

    # Depodaki parsel sayısını verir
    def __len__(self):
        return len(self._parseller)

    # Parseli depoya ekler, aynı kimlik varsa reddeder
    def ekle(self, parsel):
        if parsel.parsel_id in self._parseller:
            raise ValueError(f"Bu kimlikle parsel zaten var: {parsel.parsel_id}")
        self._parseller[parsel.parsel_id] = parsel

    # Parseli kimliğine göre siler, yoksa hata verir
    def sil(self, parsel_id):
        if parsel_id not in self._parseller:
            raise ParselBulunamadiHatasi(f"Parsel bulunamadı: {parsel_id}")
        del self._parseller[parsel_id]

    # Parseli kimliğine göre bulur, yoksa hata verir
    def bul(self, parsel_id):
        if parsel_id not in self._parseller:
            raise ParselBulunamadiHatasi(f"Parsel bulunamadı: {parsel_id}")
        return self._parseller[parsel_id]

    # Depodaki tüm parselleri liste olarak verir
    def tumunu_getir(self):
        return list(self._parseller.values())

    # Verilen durumdaki parselleri listeler
    def duruma_gore_filtrele(self, durum):
        return [p for p in self._parseller.values() if p.durum == durum]

    # Verilen toprak türündeki parselleri listeler
    def toprak_turune_gore_filtrele(self, toprak_turu):
        aranan = toprak_turu.strip().lower()
        return [p for p in self._parseller.values() if p.toprak_turu == aranan]



        # Depodaki parselleri sözlük listesi olarak verir
    def sozluk_listesi(self):
        return [p.sozluge_cevir() for p in self._parseller.values()]

    # Parselleri JSON dosyasına yazar
    def json_kaydet(self, yol):
        with open(yol, "w", encoding="utf-8") as dosya:
            json.dump(self.sozluk_listesi(), dosya, ensure_ascii=False, indent=2)

    # JSON dosyasındaki veriyi okuyup sözlük listesi olarak verir
    @staticmethod
    def json_oku(yol):
        with open(yol, "r", encoding="utf-8") as dosya:
            return json.load(dosya)