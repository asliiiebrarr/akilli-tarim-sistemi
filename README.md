# Akıllı Tarım Yönetim Sistemi

Hitit Üniversitesi, Bilgisayar Mühendisliği Bölümü, Nesne Yönelimli Programlama dersi dönem projesi.

Bir çiftliğin parsellerini, sulama planlarını ve hasat kayıtlarını yöneten sistem.

- **Ekip adı:** A.N^2
- **Ekip numarası:** 2

## Ekip Üyeleri ve Modülleri

| # | Ad Soyad | Öğrenci No | GitHub kullanıcı adı | Modül |
|---|---|---|---|---|
| 1 | Nursena Baldan | 256010011 | nursenabaldan42-coder | Modül 1: Parsel Yönetim Modülü (`module_1`) |
| 2 | Nehir Atakan | 256010009 | nnehirataknnn | Modül 2: Sulama Yönetim Modülü (`module_2`) |
| 3 | Aslı Ebrar Köse | 256010041 | asliiiebrarr | Modül 3: Hasat ve Depo Modülü (`module_3`) |

## Bağımlılıklar

- **Python sürümü:** 3.13.14
- **Ek kütüphane:** Ek kütüphane gerekmez, yalnızca Python standart kütüphanesi kullanılır.

## Kurulum ve Çalıştırma

Aşağıdaki komutların hepsi projenin ana klasöründe çalıştırılır.

1. Projeyi indirin ve klasöre girin:
   ```
   git clone https://github.com/asliiiebrarr/akilli-tarim-sistemi
   cd akilli-tarim-sistemi
   ```
2. Python sürümünü kontrol edin:
   ```
   python --version
   ```
3. Tüm projeyi (entegrasyon senaryosunu) çalıştırın:
   ```
   python main.py
   ```
4. Modül demolarını çalıştırın:
   ```
   python -m app.modules.module_1.demo
   python -m app.modules.module_2.demo
   python -m app.modules.module_3.demo
   ```
5. Bütün testleri çalıştırın:
   ```
   python -m unittest discover -s tests -t . -v
   ```

## Modüller Birbirini Nasıl Kullanıyor (Entegrasyon Senaryosu)

`main.py` dosyası aşağıdaki senaryoyu çalıştırır:

1. **Parsel oluşturulur ve ürün ekilir** (Modül 1, parsel). `ParselServisi.listeden_kur` ile tahıl, sebze ve meyve parselleri oluşturulur; `urun_ek` ile 1 ve 3 numaralı parsellere ürün (Buğday ve Elma) ekilir, 2 numaralı parsel boş bırakılır.
2. **Ekili parsel için sulama planı yapılır, boş parsele plan yapılamaz** (Modül 2, sulama → Modül 1). `SulamaServisi`, ekili 1 numaralı parsele damla sulama planı oluşturur ve sulamayı simüle eder; boş 2 numaralı parsele plan yapılmaya çalışıldığında `BosParselHatasi` fırlatır.
3. **Hasada hazır parselden hasat kaydı alınır ve parsel boşa çıkar** (Modül 3, hasat → Modül 1). 1 numaralı parsel `buyuyor` ve `hasada_hazir` durumlarına getirildikten sonra `HasatServisi.parselden_hasat_al` ile hasat kaydı alınır ve parsel boşa çıkarılır. Hasada hazır olmayan 3 numaralı parselden hasat alınmak istendiğinde `GecersizDurumGecisiHatasi` fırlatılır.

Sulama modülü parsel modülüne doğrudan bağlı değildir. `SulamaServisi`, parselin durumunu soran bir fonksiyonu dışarıdan alır ve parsel boşsa (`bos_durum`, varsayılan `"empty"`) plan oluşturmayı reddeder (`BosParselHatasi`). `main.py` içinde bağlantı şöyle kurulur:

```python
sulama_servisi = SulamaServisi(
    SulamaPlaniDeposu(), tarla_durumu_fonksiyonu(parsel_servisi), bos_durum="bos"
)
```

## Kim Neyi Yazdı

### Modül 1: Nursena Baldan, Parsel Yönetimi (`module_1`)

- `base.py`: `ParselTabani` sınıfı
- `implementations.py`: `TahilParseli`, `SebzeParseli`, `MeyveBahcesiParseli`, `SeraParseli`, `ParselServisi` sınıfları
- `repository.py`: `ParselDeposu` sınıfı
- `exceptions.py`: `ParselBulunamadiHatasi`, `GecersizDurumGecisiHatasi` sınıfları
- `demo.py`: modülün demo senaryosu
- Testler: `tests/test_module_1.py`, `tests/test_module_1_ek.py`, `tests/test_module_1_hata.py`, `tests/test_module_1_json.py`, `tests/test_module_1_rapor.py`, `tests/test_module_1_son.py`
- `main.py` içinde: 1. adım, parsellerin oluşturulması, ürün ekimi ve parselin hasada hazır duruma getirilmesi

### Modül 2: Nehir Atakan, Sulama Yönetimi (`module_2`)

- `base.py`: `SulamaPlaniTaban` sınıfı
- `implementations.py`: `DamlaSulama`, `YagmurlamaSulama`, `SalmaSulama` sınıfları
- `hatalar.py`: `SulamaHatasi`, `GecersizDurumGecisiHatasi`, `BilinmeyenSulamaTuruHatasi` sınıfları
- `plan_islemleri.py`: `PlanIslemleri` sınıfı
- `repository.py`: `SulamaPlaniDeposu`, `PlanBulunamadiHatasi`, `MukerrerPlanHatasi` sınıfları
- `servis.py`: `SulamaServisi`, `BosParselHatasi` sınıfları
- `raporlama.py`: `SulamaRaporServisi` sınıfı
- `demo.py`: modülün demo senaryosu
- Testler: `tests/test_module_2.py`, `tests/test_plan_islemleri.py`, `tests/test_repository.py`, `tests/test_servis.py`, `tests/test_raporlama.py`, `tests/test_demo.py`, `tests/test_sinir_degerleri.py`, `tests/test_ek_senaryolar.py`
- `main.py` içinde: 2. adım, ekili parsel için sulama planı yapılması

### Modül 3: Aslı Ebrar Köse, Hasat ve Depo (`module_3`)

- `base.py`: `HasatTemel` sınıfı
- `implementations.py`: `TahilHasat`, `SebzeHasat`, `MeyveHasat`, `GecersizDurumGecisiHatasi`, `HasatServisi` sınıfları
- `repository.py`: `HasatVeriDeposu` sınıfı
- `demo.py`: modülün demo senaryosu
- Testler: `tests/test_module3.py`
- `main.py` içinde: 3. adım, hasada hazır parselden hasat kaydı alınması ve parselin boşa çıkarılması

### Ortak dosyalar

- `main.py`: 1. adım Nursena Baldan, 2. adım Nehir Atakan, 3. adım Aslı Ebrar Köse
- `README.md`: Her üye kendi modül bölümünü, ortak bölümler ise ekipçe tamamlandı

## Modül 1 Hakkında

Modül 1 çiftlikteki parselleri, ürün ekim durumlarını ve parsel bazlı verim/su ihtiyacı hesaplamalarını yönetir.

- **Soyutlama ve Kalıtım:** `ParselTabani` sınıfından türeyen `TahilParseli`, `SebzeParseli`, `MeyveBahcesiParseli` ve `SeraParseli` alt sınıfları `buyume_suresi_gun()`, `tahmini_verim_kg()`, `su_ihtiyaci_litre()` ve `ozel_deger()` metotlarını kendi parsel türlerine göre uygular.
- **Kapsülleme:** Türe özgü özellikler (`_tahil_turu`, `_sulama_sikligi_gun`, `_agac_sayisi`, `_sera_sicakligi`) `@property` ve setter metotlarıyla doğrulanır.
- **Çok biçimlilik ve Metot Türleri:** `ParselServisi.toplam_su_ihtiyaci()` ve `toplam_verim()` tüm parselleri türünü bilmeden aynı arayüz üzerinden hesaplar; `sozlukten_parsel`, `listeden_kur` ve `json_yukle` sınıf metotlarıyla farklı kaynaklardan parsel üretilir.
- **Hata yönetimi:** Geçersiz değerler `ValueError`, eksik kayıt ve hatalı durum geçişleri ise `ParselBulunamadiHatasi` ve `GecersizDurumGecisiHatasi` ile yönetilir.

## Modül 2 Hakkında

Modül 2 parsellerin sulama planlarını, su tüketimini ve sulama durumlarını yönetir.

- **Soyutlama:** `SulamaPlaniTaban` soyut sınıfında `su_tuketimini_hesapla()` ve `sure_dakika_hesapla()` soyut metotlardır.
- **Kalıtım:** `DamlaSulama`, `YagmurlamaSulama` ve `SalmaSulama` bu metotları kendi formülleriyle ezer ve kendine özgü özellik ekler (damlatıcı sayısı, yağmurlama yarıçapı, su yüksekliği).
- **Kapsülleme:** Özellikler `_` ile başlayan iç alanlarda tutulur, `@property` ve setter ile doğrulanır.
- **Çok biçimlilik örnekleri:**
  1. Aynı `su_tuketimini_hesapla()` çağrısı her sulama türünde farklı sonuç verir (`SulamaServisi.sulamayi_simule_et`, `SulamaRaporServisi.planlarin_tuketimi`).
  2. `SulamaPlaniDeposu.ture_gore_filtrele` `isinstance` ile çalışır: tür sınıfı verilirse o tür, taban sınıf verilirse tüm planlar döner.
  3. `ozet_olustur()` alt sınıflarda ezilir ve `super()` ile taban sınıfın özetine türe özgü bilgi ekler.
- **Metot türleri:** örnek metotlar (`baslat`, `tamamla`, `atla`, `ekle`, `sil`), sınıf metotları (`PlanIslemleri.sozlukten_plan_olustur`, `PlanIslemleri.bugun_icin_plan_olustur`), statik metotlar (`PlanIslemleri.yagisli_mi`, `PlanIslemleri.litreyi_metrekupe_cevir`).
- **Hata yönetimi:** Geçersiz girişler `ValueError`, `TypeError` ve `SulamaHatasi`'ndan türeyen özel hatalarla ele alınır.

Yalnızca Modül 2 testlerini çalıştırmak için:
```
python -m unittest tests.test_module_2 tests.test_plan_islemleri tests.test_repository tests.test_servis tests.test_raporlama tests.test_demo tests.test_sinir_degerleri tests.test_ek_senaryolar -v
```

## Modül 3 Hakkında

Modül 3 hasat kayıtlarını, ürün raf ömrü hesaplamalarını ve depo stok çıkışlarını yönetir.

- **Soyutlama ve Kalıtım:** `HasatTemel` taban sınıfından türeyen `TahilHasat`, `SebzeHasat` ve `MeyveHasat` sınıfları `raf_omru_gun_hesapla()` ve `aciklama_olustur()` metotlarını ürün türüne göre uygular.
- **Kapsülleme:** Ürünlere özgü alanlar (`_nem_orani`, `_raf_omru_gun`, `_kalibre`) `@property` ve setter metotlarıyla sınır değer kontrollerinden geçirilir.
- **Çok biçimlilik ve Metot Türleri:** `HasatServisi.raf_omru_raporu()` depodaki tüm ürünleri aynı `aciklama_olustur()` ve `raf_omru_gun_hesapla()` çağrılarıyla sıralar; `bos_servis_olustur` sınıf metodu ile `gecis_izinli_mi` ve `verim_hesapla` statik metotları kullanılır.
- **Hata yönetimi:** Geçersiz girişler `ValueError`, izin verilmeyen durum geçişleri ve stok aşımı kontrolleri ise `GecersizDurumGecisiHatasi` ile ele alınır.

