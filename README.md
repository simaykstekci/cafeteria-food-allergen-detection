# Cafeteria Tray Food Recognition and Allergen Warning System

A two-stage computer vision project that detects food regions from cafeteria tray images, classifies them at both upper-category and fine-grained levels, manages prediction uncertainty through probability calibration and confidence thresholds, and maps recognized dishes via a recipe database to surface potential allergen warnings across the 14 Turkish Food Codex allergen groups.

## System Architecture and Pipeline

The project combines two deep learning models with an uncertainty management and recipe-matching layer:

1. **Dataset Merging and Group Splitting (`01_merge_dataset.py`, `02_group_and_split.py`):** Merges raw annotations, removes duplicates by MD5 hash, normalizes EXIF orientation, and builds group-based train/validation/test splits using similarity grouping to prevent data leakage.
2. **Detector Training (`03_train_detector.py`):** Trains a YOLO11-based detector to locate food bounding boxes on trays and assign one of five upper categories (`corba`, `ana`, `yardimci`, `tatli`, `yan`).
3. **Classifier Training (`04_train_classifier.py`, `cls_model.py`):** Feeds cropped detections into a transfer-learned EfficientNet-B0 classifier to predict selected dish classes or category-specific `diger` ("other") classes.
4. **Calibration, Threshold Optimization, and Evaluation (`05_calibrate_and_evaluate.py`, `uncertainty.py`):** Applies temperature scaling ($T$) and validation grid search to select confidence thresholds ($\tau$, $p_{\min}$, category threshold). Outputs are routed into **recognized**, **uncertain**, or **unrecognized**, and recognized dishes are linked through recipe records to the 14 Turkish Food Codex allergen groups.
5. **Inference and Review Utilities (`predict.py`, `food_pipeline.py`, `review_export.py`, `review_import.py`):** Supports end-to-end predictions on new images as well as export/import review and correction workflows.

## Dataset and Test Results

The dataset consists of 557 unique photos and 2,196 labeled food boxes. Evaluations are reported on the group-split test core (111 photos, 440 crops).

### Detector Test Results (`reports/detector_test_metrics.json`)

| Category | Precision | Recall | mAP50 | mAP50-95 |
| :--- | :---: | :---: | :---: | :---: |
| Soup (`corba`) | 0.9009 | 0.9417 | 0.9680 | 0.5594 |
| Main Dish (`ana`) | 0.8235 | 0.8600 | 0.8691 | 0.4576 |
| Side / Accompaniment (`yardimci`) | 0.7799 | 0.7959 | 0.8657 | 0.4689 |
| Dessert (`tatli`) | 0.7210 | 0.3182 | 0.5095 | 0.2539 |
| Accompaniment / Side Item (`yan`) | 0.7445 | 0.7472 | 0.7848 | 0.3822 |
| **All** | **0.7940** | **0.7326** | **0.7994** | **0.4244** |

### Classifier, Uncertainty, and End-to-End Summary (`reports/metrics_summary.md`)

- **Upper-category accuracy (crops):** 93.0% (Macro P / R / F1: 0.918 / 0.912 / 0.915)
- **Fine-class accuracy (crops, all classes):** 81.4% (Macro P / R / F1: 0.799 / 0.812 / 0.803)
- **Fine-class accuracy (crops, selected dishes):** 87.9%
- **End-to-end detection ($\text{IoU} \ge 0.5$):** Precision 0.846 / Recall 0.873
- **End-to-end accuracy on matched boxes:** Upper category 95.1% / Fine class 81.8%
- **Selected thresholds and calibration:** $\tau = 0.375$, $p_{\min} = 0.20$, category threshold $= 0.50$, $T = 0.761$
- **Uncertainty behavior (test):** Correct recognition on known dishes 87.9%, uncertain 0.0%, unrecognized 7.1%; accuracy when "recognized" 86.1%; "other" samples flagged as "unrecognized" 83.6%.

## Setup and Usage

Navigate to the project directory, activate a virtual environment, install dependencies, and run the pipeline:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install torch torchvision --index-url [https://download.pytorch.org/whl/cu124](https://download.pytorch.org/whl/cu124)
pip install -r requirements.txt
run_all.bat
