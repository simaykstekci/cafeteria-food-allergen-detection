# Yemekhane Tepsisi Yemek Tanıma ve Alerjen Uyarı Sistemi

Yemekhane tepsisi görüntülerinden yemek bölgelerini tespit eden, üst kategori ve alt sınıf düzeyinde sınıflandıran, olasılık kalibrasyonu ve güven eşikleriyle belirsizlikleri yöneten ve tanınan yemekleri reçete veritabanı üzerinden 14 Türk Gıda Kodeksi alerjen grubuyla eşleştirerek olası alerjen uyarısı sunan iki aşamalı bilgisayarlı görü projesi.

## Sistem Mimarisi ve İş Akışı

Proje, biri nesne tespiti/kategori bulma diğeri ince sınıf ayrımı yapan iki model ve belirsizlik yönetim katmanından oluşur:

1. **Veri Birleştirme ve Bölme (`01_merge_dataset.py`, `02_group_and_split.py`):** Ham etiketler birleştirilir, MD5 ile yinelenen görseller temizlenir, EXIF yönlendirmeleri düzeltilir ve benzerlik gruplamasıyla veri sızıntısı önlenerek grup bazlı eğitim / doğrulama / test ayrımı oluşturulur.
2. **Dedektör Eğitimi (`03_train_detector.py`):** YOLO11 tabanlı dedektör ile tepsideki yemek kutuları bulunur ve 5 üst kategoriye (`corba`, `ana`, `yardimci`, `tatli`, `yan`) ayrılır.
3. **Sınıflandırıcı Eğitimi (`04_train_classifier.py`, `cls_model.py`):** Kırpılan bölgeler transfer öğrenme ile eğitilen EfficientNet-B0 modeline verilir; seçili yemek sınıfları ve kategori bazlı `diger` sınıfları tahmin edilir.
4. **Kalibrasyon, Eşik Optimizasyonu ve Değerlendirme (`05_calibrate_and_evaluate.py`, `uncertainty.py`):** Sıcaklık ölçekleme ($T$) ve doğrulama kümesinde yapılan tarama ile güven eşikleri ($\tau$, $p_{\min}$, kategori eşiği) belirlenir. Çıktılar **tanınan**, **kararsız** veya **tanınamadı** olarak sınıflandırılır; tanınan yemekler reçete kayıtları üzerinden 14 TGKK alerjen grubuna bağlanır.
5. **Çıkarım ve İnceleme Araçları (`predict.py`, `food_pipeline.py`, `review_export.py`, `review_import.py`):** Yeni görüntüler üzerinde uçtan uca tahmin alma ve inceleme/düzeltme döngüleri için kullanılır.

## Veri Seti ve Test Sonuçları

Veri seti 557 tekil fotoğraf ve 2.196 etiketli yemek kutusundan oluşmaktadır. Değerlendirmeler grup bazlı ayrılmış test çekirdeğinde (111 fotoğraf, 440 kırpım) gerçekleştirilmiştir.

### Dedektör Test Sonuçları (`reports/detector_test_metrics.json`)

| Kategori | Precision | Recall | mAP50 | mAP50-95 |
| :--- | :---: | :---: | :---: | :---: |
| Çorba | 0,9009 | 0,9417 | 0,9680 | 0,5594 |
| Ana yemek | 0,8235 | 0,8600 | 0,8691 | 0,4576 |
| Yardımcı yemek | 0,7799 | 0,7959 | 0,8657 | 0,4689 |
| Tatlı | 0,7210 | 0,3182 | 0,5095 | 0,2539 |
| Yan ürün | 0,7445 | 0,7472 | 0,7848 | 0,3822 |
| **Tümü** | **0,7940** | **0,7326** | **0,7994** | **0,4244** |

### Sınıflandırıcı, Belirsizlik ve Uçtan Uca Özet (`reports/metrics_summary.md`)

- **Üst kategori doğruluğu (kırpım):** %93,0 (Makro P / R / F1: 0,918 / 0,912 / 0,915)
- **Alt sınıf doğruluğu (kırpım, tüm sınıflar):** %81,4 (Makro P / R / F1: 0,799 / 0,812 / 0,803)
- **Alt sınıf doğruluğu (seçili yemekler):** %87,9
- **Uçtan uca tespit ($\text{IoU} \ge 0,5$):** Precision 0,846 / Recall 0,873
- **Uçtan uca eşleşen kutularda doğruluk:** Üst kategori %95,1 / Alt sınıf %81,8
- **Seçilen eşikler ve kalibrasyon:** $\tau = 0,375$, $p_{\min} = 0,20$, kategori eşiği $= 0,50$, $T = 0,761$
- **Belirsizlik davranışı (test):** Bilinen yemeklerde doğru tanınma %87,9, kararsız %0,0, tanınamadı %7,1; "tanınan" kararlarda doğruluk %86,1; "diğer" örneklerin "tanınamadı" olarak işaretlenme oranı %83,6.

## Kurulum ve Çalıştırma

Proje dizinine geçip sanal ortamı aktifleştirdikten sonra bağımlılıkları kurabilir ve hattı çalıştırabilirsin:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install torch torchvision --index-url [https://download.pytorch.org/whl/cu124](https://download.pytorch.org/whl/cu124)
pip install -r requirements.txt
run_all.bat
İhtiyaca göre betikler parametrelerle ayrı ayrı da çalıştırılabilir:

DOS
python 03_train_detector.py --model yolo11n.pt --epochs 15 --workers 0
python 04_train_classifier.py --epochs 10 --workers 0
python 05_calibrate_and_evaluate.py

Proje Yapısı
01_merge_dataset.py – Veri birleştirme, tekilleştirme ve sınıf eşleme

02_group_and_split.py – Benzerlik gruplama ve train/val/test bölme

03_train_detector.py – YOLO11 dedektör eğitimi ve test metrikleri

04_train_classifier.py & cls_model.py – EfficientNet-B0 sınıflandırıcı eğitimi ve model tanımı

05_calibrate_and_evaluate.py & uncertainty.py – Sıcaklık kalibrasyonu, eşik seçimi ve uçtan uca değerlendirme

predict.py & food_pipeline.py – Çıkarım ve boru hattı yardımcıları

review_export.py & review_import.py – Etiket/tahmin gözden geçirme dışa ve içe aktarma araçları

reports/ – Üretilen metrik dosyaları (metrics_summary.md, metrics.json, detector_test_metrics.json), karmaşıklık matrisleri, eşik eğrisi ve örnek tepsi çıktıları (examples/)
