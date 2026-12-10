import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont, ImageOps

import config as C
from cls_model import eval_transform, load_classifier
from uncertainty import AMBIGUOUS, RECOGNIZED, UNKNOWN, category_probs, decide, softmax


def _load_image(img):
    if isinstance(img, (str, Path)):
        img = Image.open(img)
    elif isinstance(img, np.ndarray):
        img = Image.fromarray(img[..., ::-1] if img.ndim == 3 else img)
    return ImageOps.exif_transpose(img).convert("RGB")


def crop_box(img, xyxy, pad=C.CROP_PAD):
    W, H = img.size
    x1, y1, x2, y2 = xyxy
    pw, ph = (x2 - x1) * pad, (y2 - y1) * pad
    return img.crop((max(0, x1 - pw), max(0, y1 - ph), min(W, x2 + pw), min(H, y2 + ph)))


class FoodAnalyzer:
    def __init__(self, detector_path=C.MODELS_DIR / "detector.pt",
                 classifier_path=C.MODELS_DIR / "classifier.pt",
                 meta_path=C.MODELS_DIR / "classifier_meta.json", device=None):
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self.classifier, ckpt = load_classifier(classifier_path, self.device)
        self.classes = ckpt["classes"]
        self.tf = eval_transform(ckpt["img_size"])
        meta = {}
        if Path(meta_path).exists():
            meta = json.loads(Path(meta_path).read_text(encoding="utf-8"))
        self.T = meta.get("temperature", 1.0)
        th = meta.get("thresholds", {})
        self.tau = th.get("tau", C.DEFAULT_CONF_THRESHOLD)
        self.pair_min = th.get("pair_min", C.DEFAULT_PAIR_MIN)
        self.cat_tau = th.get("cat_tau", C.DEFAULT_CATEGORY_THRESHOLD)
        self.detector = None
        if detector_path and Path(detector_path).exists():
            from ultralytics import YOLO
            self.detector = YOLO(str(detector_path))
            self.det_names = self.detector.names

    @torch.no_grad()
    def classify_crops(self, crops, batch=32):
        out = []
        for i in range(0, len(crops), batch):
            x = torch.stack([self.tf(c) for c in crops[i:i + batch]]).to(self.device)
            out.append(self.classifier(x).float().cpu().numpy())
        if not out:
            return np.zeros((0, len(self.classes)))
        return softmax(np.concatenate(out), self.T)

    def detect(self, img, conf=C.DET_CONF):
        dev = 0 if self.device.type == "cuda" else "cpu"
        res = self.detector.predict(img, conf=conf, iou=0.5, verbose=False, device=dev)[0]
        dets = []
        for b, c, s in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy(), res.boxes.conf.cpu().numpy()):
            dets.append({"bbox": [float(v) for v in b], "det_category": self.det_names[int(c)], "det_conf": float(s)})
        return dets

    def decide_one(self, p, det_category=None, det_conf=0.0):
        cprob = category_probs(p, self.classes)
        if det_category is not None:
            cprob = {k: (v + (det_conf if k == det_category else 0.0)) / (1.0 + det_conf) for k, v in cprob.items()}
        return decide(p, self.classes, self.tau, self.pair_min, self.cat_tau, cat_override=cprob)

    def analyze(self, image, det_conf=C.DET_CONF):
        if self.detector is None:
            raise RuntimeError("models/detector.pt bulunamadi")
        img = _load_image(image)
        dets = self.detect(img, det_conf)
        probs = self.classify_crops([crop_box(img, d["bbox"]) for d in dets])
        items = []
        for d, p in zip(dets, probs):
            dec = self.decide_one(p, d["det_category"], d["det_conf"])
            items.append({**d, **dec, "display": self.display_text(dec),
                          "allergen_lookup": dec["status"] != UNKNOWN})
        return {"image_size": list(img.size), "items": items,
                "thresholds": {"tau": self.tau, "pair_min": self.pair_min, "cat_tau": self.cat_tau}}

    @staticmethod
    def display_text(dec):
        cat = C.display_name(dec["category"]) if dec["category"] else "Belirsiz"
        if dec["status"] == RECOGNIZED:
            c = dec["classes"][0]
            return f"{cat} → {C.display_name(c['class'])} %{100 * c['prob']:.0f}"
        if dec["status"] == AMBIGUOUS:
            a, b = dec["classes"]
            return (f"{cat} → {C.display_name(a['class'])} %{100 * a['prob']:.0f} / "
                    f"{C.display_name(b['class'])} %{100 * b['prob']:.0f} (kararsız)")
        if dec["category"]:
            return f"{cat} - yemek tanınamadı"
        return "Tanınamadı / belirsiz"

    def draw(self, image, result, out_path):
        img = _load_image(image)
        d = ImageDraw.Draw(img)
        lw = max(3, img.size[0] // 300)
        try:
            font = ImageFont.truetype("arial.ttf", max(16, img.size[0] // 45))
        except OSError:
            font = ImageFont.load_default()
        colors = {RECOGNIZED: (0, 160, 90), AMBIGUOUS: (235, 140, 0), UNKNOWN: (210, 40, 40)}
        for it in result["items"]:
            x1, y1, x2, y2 = it["bbox"]
            col = colors[it["status"]]
            d.rectangle([x1, y1, x2, y2], outline=col, width=lw)
            tb = d.textbbox((x1, y1), it["display"], font=font)
            d.rectangle([tb[0] - 2, tb[1] - 2, tb[2] + 2, tb[3] + 2], fill=col)
            d.text((x1, y1), it["display"], fill="white", font=font)
        img.save(out_path)
