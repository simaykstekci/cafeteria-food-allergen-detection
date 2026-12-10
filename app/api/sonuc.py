import json
from pathlib import Path

VERITABANI_YOLU = Path(__file__).parent / "yemek_veritabani.json"

KATEGORI_ADI = {
    "corba": "Çorba", "ana": "Ana Yemek", "yardimci": "Yardımcı Yemek",
    "tatli": "Tatlı", "yan": "Yan Ürün",
}


def veritabani_yukle(yol=VERITABANI_YOLU):
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def aday_olustur(db, sinif, guven):
    yemek = db["yemekler"].get(sinif)
    if yemek is None:
        return {
            "key": sinif, "dish_name": sinif,
            "category": KATEGORI_ADI.get(sinif.split("__")[0]),
            "confidence": round(guven, 3),
            "ingredients": [], "allergens": [], "missing_in_db": True,
        }
    return {
        "key": sinif,
        "dish_name": yemek["ad"],
        "category": yemek["kategori"],
        "confidence": round(guven, 3),
        "ingredients": yemek["malzemeler"],
        "allergens": [
            {
                "no": a["no"],
                "name": a["ad"],
                "status": a["durum"],
                "status_text": db["durum_kodlari"].get(a["durum"], ""),
                "reason": a["gerekce"],
            }
            for a in yemek["alerjenler"]
        ],
        "sources": yemek.get("kaynaklar", []),
        "missing_in_db": False,
    }


def bolge_olustur(db, bolge):
    durum = bolge["status"]
    kategori = KATEGORI_ADI.get(bolge.get("category"))

    if durum == "unknown":
        adaylar = []
    else:
        adaylar = [aday_olustur(db, s, g) for s, g in bolge["candidates"]]
        if kategori is None:
            kategoriler = {a["category"] for a in adaylar if a["category"]}
            kategori = kategoriler.pop() if len(kategoriler) == 1 else "Kategori belirsiz"

    return {
        "category": kategori,
        "status": durum,
        "box": bolge.get("box"),
        "candidates": adaylar,
    }


def cevap_olustur(db, bolgeler, esikler=None):
    return {
        "regions": [bolge_olustur(db, b) for b in bolgeler],
        "thresholds": esikler or {},
    }
