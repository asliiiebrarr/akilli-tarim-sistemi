# Akıllı Tarım Yönetim Sistemi

Bir çiftliğin parsellerini, sulama planlarını, hasatlarını ve satışlarını yöneten Nesne Yönelimli Programlama dersi projesi.

## Modül 1: Parsel Yönetim Modülü

Parsellerin, toprak bilgilerinin ve ekili ürünlerin yönetimi. Yol: `app/modules/module_1`

- `base.py`: soyut `ParselTabani` sınıfı
- `implementations.py`: `TahilParseli`, `SebzeParseli`, `MeyveBahcesiParseli`, `SeraParseli` ve `ParselServisi`
- `repository.py`: `ParselDeposu` (ekleme, silme, arama, filtreleme, JSON kaydetme)
- `rapor.py`: `ParselRaporu`
- `exceptions.py`: özel hata sınıfları
- `demo.py`: çalışır demo senaryosu

## Gereksinimler

- Python 3.10 veya üstü
- Ek paket gerekmez, yalnızca standart kütüphane kullanılır

## Çalıştırma

Proje ana klasöründe:

    python -m app.modules.module_1.demo

## Testler

    python -m unittest discover -s tests -t . -v
