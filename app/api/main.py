from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from model import fotograf_ac, model_yukle
from sonuc import cevap_olustur, veritabani_yukle

db = veritabani_yukle()
model = model_yukle(db["yemekler"].keys())

app = FastAPI(title="Yemek Tanıma API")

app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"ok": True, "model": model.ad, "dish_count": len(db["yemekler"])}


@app.get("/dishes")
def dishes():
    return {k: {"name": v["ad"], "category": v["kategori"]}
            for k, v in db["yemekler"].items()}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    veri = await file.read()
    print("Fotoğraf geldi:", file.filename, len(veri), "bayt")
    try:
        foto = fotograf_ac(veri)
    except Exception:
        raise HTTPException(status_code=400, detail="Gönderilen dosya fotoğraf değil.")

    bolgeler = model.tahmin_et(foto)
    return cevap_olustur(db, bolgeler, model.esikler)
