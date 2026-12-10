# Yemek Tanıma – Uygulama + API

## 1. Sunucuyu başlat (bilgisayarda)

```bash
cd api
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

- `--host 0.0.0.0` şart, yoksa telefon bağlanamaz.
- Tarayıcıda `http://localhost:8000/health` açılınca `"model": "sahte"` veya `"gercek"` görünür.
- `http://localhost:8000/docs` adresinden fotoğraf yükleyip API'yi deneyebilirsiniz.

## 2. Uygulamayı başlat

```bash
cd yemek-app
npm install
npx expo start
```

`App.js` içindeki `API_URL` değerini bilgisayarın yerel IP adresiyle değiştirin
(Windows: `ipconfig`, Mac: `ipconfig getifaddr en0`). Telefondaki Expo Go ile QR kodu okutun.

## 3. Gerçek model (hazır)

Eğitilmiş model dosyaları `api/model_kodu/models/` içinde hazır gelir: `detector.pt`, `classifier.pt`, `classifier_meta.json` (12 yemek ve 5 "diğer" sınıfı). `requirements.txt` torch, torchvision ve ultralytics dahil kurulumu da yapar. Sunucu açılınca terminalde "Gerçek model yüklendi" yazmalı, `/health` adresinde `"model": "gercek"` görünmeli. Test sonuçları `model_sonuclari/metrics_summary.md` içinde.

Not: `pip install torch` Windows'ta GPU'suz sürümü kurar. Tahmin için bu yeterli, bir fotoğraf bir iki saniyede işlenir.

### Modeli yeniden eğitince güncellemek

Kişi 1 eğitimi (`run_all.bat`) bitirince kendi `models/` klasöründe şu 3 dosya oluşur:
`detector.pt`, `classifier.pt`, `classifier_meta.json`.

1. Bu 3 dosyayı **aynı adlarla** `api/model_kodu/models/` klasörüne kopyalayın.
2. Sunucuyu yeniden başlatın. Terminalde "Gerçek model yüklendi" yazmalı,
   `http://localhost:8000/health` adresinde `"model": "gercek"` görünmeli.

Eşikleri (emin değil / kararsız) Kişi 1'in kalibrasyon adımı seçer ve
`classifier_meta.json` içine yazar; sunucu bunları oradan okur.
`api/model_kodu/` içindeki .py dosyaları Kişi 1'in kodudur, değiştirmeyin.

## Dosyalar

| Dosya | Ne yapar |
|---|---|
| `api/main.py` | FastAPI uç noktaları: `/health`, `/dishes`, `/analyze` |
| `api/model.py` | Sahte model + Kişi 1'in FoodAnalyzer'ını saran gerçek model |
| `api/model_kodu/` | Kişi 1'in çıkarım kodu; `models/` içine model dosyaları konur |
| `api/sonuc.py` | Model çıktısını veritabanıyla (malzeme/alerjen) birleştirir |
| `api/yemek_veritabani.json` | Kişi 2'nin reçete/alerjen veritabanı |
| `yemek-app/App.js` | Mobil uygulama |
