import json
import numpy as np
import cv2
from pathlib import Path

JSON_DIR   = r"C:\Users\DELL\Desktop\PFA_Zenodo\output\annotations_test"
OUTPUT_DIR = r"C:\Users\DELL\Desktop\PFA_Zenodo\output\masks_labelme"
COLOR_DIR  = r"C:\Users\DELL\Desktop\PFA_Zenodo\output\masks_color"

Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
Path(COLOR_DIR).mkdir(parents=True, exist_ok=True)

# Fonction pour normaliser les labels
def normalize_label(label):
    return label.replace("\n", "").replace("  ", " ").strip().lower()

# Labels normalisés
LABELS_MAP = {
    "oop (ooplasme)":             1,
    "pvs (espace périvitellin)":  2,
    "zp(zone pellucida)":         3,
    "pbi(corps polaire)":         4,
}

ORDRE = [3, 2, 1, 4]  # ZP → PVS → OOP → PBI

COLORS = {
    0: [30,  30,  30],
    1: [100, 149, 237],  # OOP → bleu
    2: [255, 215,   0],  # PVS → jaune
    3: [255, 100,   0],  # ZP  → orange
    4: [180,   0, 255],  # PBI → violet
}

json_files = list(Path(JSON_DIR).glob("*.json"))
print(f"Fichiers JSON trouvés : {len(json_files)}")

ok = 0

for json_path in json_files:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    h = data["imageHeight"]
    w = data["imageWidth"]
    mask = np.zeros((h, w), dtype=np.uint8)

    # Regrouper les shapes par classe normalisée
    shapes_by_class = {}
    for shape in data["shapes"]:
        label_norm = normalize_label(shape["label"])
        class_val  = LABELS_MAP.get(label_norm, 0)
        if class_val > 0:
            points = np.array(shape["points"], dtype=np.int32)
            shapes_by_class[class_val] = points

    # Dessiner dans l'ordre ZP → PVS → OOP → PBI
    for class_val in ORDRE:
        if class_val in shapes_by_class:
            cv2.fillPoly(mask, [shapes_by_class[class_val]], color=class_val)

    nom = json_path.stem

    # Masque brut
    cv2.imwrite(str(Path(OUTPUT_DIR) / (nom + "_mask.png")), mask)

    # Masque coloré
    mask_color = np.zeros((h, w, 3), dtype=np.uint8)
    for val, color in COLORS.items():
        mask_color[mask == val] = color
    cv2.imwrite(
        str(Path(COLOR_DIR) / (nom + "_color.png")),
        cv2.cvtColor(mask_color, cv2.COLOR_RGB2BGR)
    )

    zones = [name for val, name in [(1,"OOP"),(2,"PVS"),(3,"ZP"),(4,"PBI")]
             if np.any(mask == val)]
    print(f"  ✅ {nom} → zones: {zones}")
    ok += 1

print(f"\n✅ Terminé : {ok} masques créés")