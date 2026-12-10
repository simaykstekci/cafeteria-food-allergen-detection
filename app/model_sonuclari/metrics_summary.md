# Test sonuçları

| Ölçüt | Değer | Hedef |
|---|---|---|
| Üst kategori doğruluğu (kırpım) | %93.4 | ≥ %85 ✔ |
| Alt sınıf doğruluğu (kırpım, tüm sınıflar) | %84.5 | ≥ %75 ✔ |
| Alt sınıf doğruluğu (sadece seçili yemekler) | %89.0 | |
| Kategori makro P / R / F1 | 0.917 / 0.923 / 0.920 | |
| Alt sınıf makro P / R / F1 | 0.844 / 0.835 / 0.837 | |
| Uçtan uca tespit P / R (IoU≥0.5) | 0.857 / 0.911 | |
| Uçtan uca kategori doğruluğu (eşleşen) | %93.3 | |
| Uçtan uca alt sınıf doğruluğu (eşleşen) | %85.0 | |
| Detektör mAP50 / mAP50-95 | 0.814 / 0.470 | |

## Sabit test çekirdeği (111 fotoğraf, 440 kırpım) — turlar arası karşılaştırma için

| Ölçüt | Değer |
|---|---|
| Üst kategori doğruluğu | %93.4 |
| Alt sınıf doğruluğu | %84.5 |
| Kategori / alt sınıf makro F1 | 0.920 / 0.837 |
| Uçtan uca kategori / alt sınıf doğruluğu | %93.3 / %85.0 |

## Belirsizlik davranışı (test)

- Seçilen eşikler (doğrulamadan): τ = 0.675, pair_min = 0.1, kategori eşiği = 0.5, sıcaklık T = 0.864
- Bilinen yemeklerin doğru tanınma oranı: %80.4
- Bilinen yemeklerde 'kararsız' oranı: %2.1, 'tanınamadı' oranı: %15.7
- 'Tanınan' denildiğinde doğruluk: %94.2
- 'Diğer' yemeklerin 'tanınamadı' olarak işaretlenme oranı: %93.7

## Benzer çiftler

- corba__mercimek <-> corba__ezogelin: 0/24 ve 2/21 karıştırıldı
- yardimci__pirinc_pilavi <-> yardimci__bulgur_pilavi: 0/30 ve 0/29 karıştırıldı

## Sınıf bazında (test, kırpım)

| Sınıf | Precision | Recall | F1 | n |
|---|---|---|---|---|
| corba__mercimek | 0.840 | 0.875 | 0.857 | 24 |
| corba__ezogelin | 0.818 | 0.857 | 0.837 | 21 |
| corba__yayla | 0.957 | 0.880 | 0.917 | 25 |
| yardimci__pirinc_pilavi | 1.000 | 0.933 | 0.966 | 30 |
| yardimci__bulgur_pilavi | 1.000 | 0.931 | 0.964 | 29 |
| yardimci__makarna | 0.917 | 0.880 | 0.898 | 25 |
| ana__etli_sulu_yemek | 0.690 | 0.800 | 0.741 | 25 |
| ana__fasulye | 0.900 | 0.692 | 0.783 | 13 |
| ana__kofte | 0.727 | 0.615 | 0.667 | 13 |
| yan__salata | 0.953 | 0.976 | 0.965 | 42 |
| yan__ekmek | 0.963 | 1.000 | 0.981 | 26 |
| yan__ayran | 0.889 | 1.000 | 0.941 | 8 |
| corba__diger | 0.788 | 0.788 | 0.788 | 33 |
| ana__diger | 0.698 | 0.755 | 0.725 | 49 |
| yardimci__diger | 0.533 | 0.571 | 0.552 | 14 |
| tatli__diger | 0.826 | 0.864 | 0.844 | 22 |
| yan__diger | 0.842 | 0.780 | 0.810 | 41 |
