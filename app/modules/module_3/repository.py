from app.modules.module_3.base import HasatTemel


# Aranan kayıt bulunamayınca fırlatılan hata
class KayitBulunamadiHatasi(Exception):
    pass


# Hasat kayıtlarını sözlükte tutan veri deposu sınıfı
class HasatVeriDeposu:
    def __init__(self):
        self._kayitlar = {}

    # Dışarıdan verilen hasat listesinden depo oluşturur
    @classmethod
    def listeden_olustur(cls, hasatlar):
        depo = cls()
        for hasat in hasatlar:
            depo.ekle(hasat)
        return depo

    # Yeni hasat kaydı ekler, aynı ID varsa reddeder
    def ekle(self, hasat):
        if not isinstance(hasat, HasatTemel):
            raise TypeError("Sadece hasat kaydı eklenebilir.")
        if hasat.hasat_id in self._kayitlar:
            raise ValueError(f"{hasat.hasat_id} numaralı kayıt zaten var.")
        self._kayitlar[hasat.hasat_id] = hasat

    # ID ile kaydı siler ve silinen kaydı döndürür
    def sil(self, hasat_id):
        if hasat_id not in self._kayitlar:
            raise KayitBulunamadiHatasi(f"{hasat_id} numaralı kayıt bulunamadı.")
        return self._kayitlar.pop(hasat_id)

    # ID ile kaydı bulur
    def id_ile_bul(self, hasat_id):
        if hasat_id not in self._kayitlar:
            raise KayitBulunamadiHatasi(f"{hasat_id} numaralı kayıt bulunamadı.")
        return self._kayitlar[hasat_id]

    # Ürün adına göre kayıtları listeler
    def urune_gore_filtrele(self, urun_adi):
        return [h for h in self._kayitlar.values() if h.urun_adi.lower() == urun_adi.lower()]

    # Duruma göre kayıtları listeler
    def duruma_gore_filtrele(self, durum):
        return [h for h in self._kayitlar.values() if h.durum == durum]

    # Kaliteye göre kayıtları listeler
    def kaliteye_gore_filtrele(self, kalite):
        return [h for h in self._kayitlar.values() if h.kalite == kalite]

    # Tüm kayıtları liste olarak döndürür
    def hepsini_getir(self):
        return list(self._kayitlar.values())

    # Depodaki kayıt sayısını döndürür
    def __len__(self):
        return len(self._kayitlar)