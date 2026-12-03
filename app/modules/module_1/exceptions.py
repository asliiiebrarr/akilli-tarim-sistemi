# Geçersiz alan değeri için hata
class GecersizAlanHatasi(ValueError):
    pass


# Geçersiz durum veya durum geçişi için hata
class GecersizDurumGecisiHatasi(ValueError):
    pass


# Parsel bulunamadığında fırlatılan hata
class ParselBulunamadiHatasi(LookupError):
    pass