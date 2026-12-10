# akilli-tarim-sistemi
# Akıllı Tarım Yönetim Sistemi

Bir çiftliğin parsellerini, sulama planlarını, hasatlarını ve ürün satışlarını yöneten nesne yönelimli Python projesi (Hitit Üniversitesi, Nesne Yönelimli Programlama dersi).

## Modül 3: Hasat ve Depo (`app/modules/module_3`)

- `base.py`: soyut `HasatTemel` sınıfı
- `implementations.py`: `TahilHasat`, `SebzeHasat`, `MeyveHasat` alt sınıfları ve `HasatServisi`
- `repository.py`: `HasatVeriDeposu`

## Bağımlılıklar

Python 3.10 veya üzeri. Ek paket gerekmez (sadece standart kütüphane).

## Nasıl çalıştırılır

Testler için proje kök klasöründe:

    python -m unittest tests.test_module_3 -v

Windows'ta `python` çalışmazsa `py` kullanılabilir.
