from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RAW_DIR = DATA / "raw"
EXTRACT_DIR = DATA / "raw_extracted"
MERGED_DIR = DATA / "merged"
DET_DIR = DATA / "det"
CLS_DIR = DATA / "cls"
STATS_DIR = DATA / "stats"
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
RUNS_DIR = ROOT / "runs"

SEED = 42
SPLIT_RATIOS = {"train": 0.70, "val": 0.10, "test": 0.20}

CATEGORIES = ["corba", "ana", "yardimci", "tatli", "yan"]

CATEGORY_ALIASES = {
    "corba": "corba", "soup": "corba",
    "ana": "ana", "anayemek": "ana", "ana_yemek": "ana",
    "yardimci": "yardimci", "yardimciyemek": "yardimci", "yardimci_yemek": "yardimci",
    "tatli": "tatli",
    "yan": "yan", "yanurun": "yan", "yan_urun": "yan",
}

SUBCLASS_ALIASES = {
    "yogurt": "yayla",
    "etlisulu": "etli_sulu_yemek",
    "kuru_fasulye": "fasulye",
}
SUBCLASS_ALIAS_CATEGORIES = {"yogurt": {"corba"}, "etlisulu": {"ana"}, "kuru_fasulye": {"ana"}}

SELECTED_SUBCLASSES = [
    "corba__mercimek",
    "corba__ezogelin",
    "corba__yayla",
    "yardimci__pirinc_pilavi",
    "yardimci__bulgur_pilavi",
    "yardimci__makarna",
    "ana__etli_sulu_yemek",
    "ana__fasulye",
    "ana__kofte",
    "yan__salata",
    "yan__ekmek",
    "yan__ayran",
]

DISPLAY_NAMES = {
    "corba": "Çorba", "ana": "Ana Yemek", "yardimci": "Yardımcı Yemek",
    "tatli": "Tatlı", "yan": "Yan Ürün",
    "corba__mercimek": "Mercimek Çorbası",
    "corba__ezogelin": "Ezogelin Çorbası",
    "corba__yayla": "Yayla Çorbası",
    "corba__domates": "Domates Çorbası",
    "yardimci__pirinc_pilavi": "Pirinç Pilavı",
    "yardimci__bulgur_pilavi": "Bulgur Pilavı",
    "yardimci__makarna": "Makarna",
    "yan__salata": "Salata",
    "yan__yogurt": "Yoğurt",
    "yan__ekmek": "Ekmek",
    "yan__ayran": "Ayran",
    "ana__etli_sulu_yemek": "Etli Sulu Yemek",
    "ana__fasulye": "Kuru Fasulye / Nohut",
    "ana__kofte": "Köfte",
    "ana__nohut": "Nohut", "ana__patates_yemegi": "Patates Yemeği",
    "ana__patlican_yemegi": "Patlıcan Yemeği", "ana__tavuk": "Tavuk",
    "ana__et_yemegi": "Et Yemeği", "ana__mercimek_yemegi": "Mercimek Yemeği",
}


def fine_classes():
    return list(SELECTED_SUBCLASSES) + [f"{c}__diger" for c in CATEGORIES]


def category_of(fine_name: str) -> str:
    return fine_name.split("__", 1)[0]


def to_model_class(unified_name: str) -> str:
    if unified_name in SELECTED_SUBCLASSES:
        return unified_name
    return f"{category_of(unified_name)}__diger"


def display_name(key: str) -> str:
    if key in DISPLAY_NAMES:
        return DISPLAY_NAMES[key]
    if key.endswith("__diger"):
        return f"{DISPLAY_NAMES.get(category_of(key), category_of(key))} (diğer)"
    return key


GROUP_DHASH_STRICT = 65
GROUP_DHASH_LOOSE = 92
GROUP_COLOR_MAX = 0.20
GROUP_COLOR_ONLY_MAX = 0.13
MANUAL_GROUPS_CSV = DATA / "manual_groups.csv"
FROZEN_TEST_CSV = DATA / "frozen_test.csv"

CROP_PAD = 0.08
CROP_MIN_SIDE = 24

DEFAULT_CONF_THRESHOLD = 0.60
DEFAULT_PAIR_MIN = 0.20
DEFAULT_CATEGORY_THRESHOLD = 0.50
DET_CONF = 0.25
DET_IOU_MATCH = 0.50
