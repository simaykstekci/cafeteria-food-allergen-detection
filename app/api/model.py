import hashlib
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

MODEL_KODU = Path(__file__).parent / "model_kodu"
MODEL_KLASORU = MODEL_KODU / "models"
DETECTOR = MODEL_KLASORU / "detector.pt"
CLASSIFIER = MODEL_KLASORU / "classifier.pt"


def fotograf_ac(veri: bytes) -> Image.Image:
    foto = Image.open(io.BytesIO(veri))
    foto = ImageOps.exif_transpose(foto)
    return foto.convert("RGB")


class SahteModel:
    ad = "sahte"
    esikler = {"tau": 0.60, "pair_min": 0.20, "cat_tau": 0.50}

    def __init__(self, siniflar):
        self.siniflar = list(siniflar)

    def tahmin_et(self, foto: Image.Image):
        tohum = int(hashlib.md5(foto.tobytes()[:50000]).hexdigest(), 16)
        n = len(self.siniflar)
        a = self.siniflar[tohum % n]
        b = self.siniflar[(tohum // 7) % n]
        if b == a:
            b = self.siniflar[(tohum + 1) % n]
        g, y = foto.size
        return [
            {"box": [0, 0, g // 2, y // 2], "status": "ok",
             "category": a.split("__")[0], "candidates": [(a, 0.93)]},
            {"box": [g // 2, 0, g, y // 2], "status": "uncertain",
             "category": None, "candidates": [(b, 0.48), (a, 0.41)]},
            {"box": [0, y // 2, g, y], "status": "unknown",
             "category": "tatli", "candidates": []},
        ]


class Kisi1Model:
    ad = "gercek"
    DURUM = {"taninan": "ok", "kararsiz": "uncertain", "taninamadi": "unknown"}

    def __init__(self):
        sys.path.insert(0, str(MODEL_KODU))
        from food_pipeline import FoodAnalyzer
        self.analyzer = FoodAnalyzer(
            detector_path=DETECTOR,
            classifier_path=CLASSIFIER,
            meta_path=MODEL_KLASORU / "classifier_meta.json",
        )
        self.siniflar = list(self.analyzer.classes)
        self.esikler = {"tau": self.analyzer.tau, "pair_min": self.analyzer.pair_min,
                        "cat_tau": self.analyzer.cat_tau}

    def tahmin_et(self, foto: Image.Image):
        sonuc = self.analyzer.analyze(foto)
        return [donustur(it) for it in sonuc["items"]]


def donustur(it):
    return {
        "box": [round(v) for v in it["bbox"]],
        "status": Kisi1Model.DURUM.get(it["status"], "unknown"),
        "category": it.get("category"),
        "candidates": [(c["class"], c["prob"]) for c in it.get("classes", [])],
    }


def model_yukle(db_siniflari):
    if DETECTOR.exists() and CLASSIFIER.exists():
        model = Kisi1Model()
        secili = {s for s in model.siniflar if not s.endswith("__diger")}
        eksik = secili - set(db_siniflari)
        if eksik:
            print("UYARI: Bu model sınıfları veritabanında yok:", sorted(eksik))
        print("Gerçek model yüklendi. Eşikler:", model.esikler)
        return model
    print("Model dosyaları bulunamadı (api/model_kodu/models/), SAHTE model kullanılıyor.")
    return SahteModel(db_siniflari)
