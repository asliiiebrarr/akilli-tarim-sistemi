# Sulama modülündeki tüm özel hataların ortak üst sınıfı
class SulamaHatasi(Exception):
    pass


# İzin verilmeyen bir durum geçişi denendiğinde fırlatılır
class GecersizDurumGecisiHatasi(SulamaHatasi):
    # Eski ve yeni durumu saklar ve anlaşılır bir mesaj üretir
    def __init__(self, eski_durum, yeni_durum):
        self.eski_durum = eski_durum
        self.yeni_durum = yeni_durum
        super().__init__(f"'{eski_durum}' durumundan '{yeni_durum}' durumuna geçilemez")


# Tanımsız bir sulama türü istendiğinde fırlatılır
class BilinmeyenSulamaTuruHatasi(SulamaHatasi):
    # Geçersiz tür adını saklar ve anlaşılır bir mesaj üretir
    def __init__(self, tur):
        self.tur = tur
        super().__init__(f"Bilinmeyen sulama türü: {tur}")