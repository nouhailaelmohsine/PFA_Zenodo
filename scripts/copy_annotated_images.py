# script : copy_annotated_images.py
import shutil
from pathlib import Path

JSON_DIR   = r"C:\Users\DELL\Desktop\PFA_Zenodo\output\annotations_test"
IMAGES_SRC = r"C:\Users\DELL\Downloads\SegmentationCortex\SegmentationCortex\human\clin1\input"
IMAGES_DST = r"C:\Users\DELL\Desktop\PFA_Zenodo\data\input"

Path(IMAGES_DST).mkdir(parents=True, exist_ok=True)

json_files = list(Path(JSON_DIR).glob("*.json"))
print(f"Annotations trouvées : {len(json_files)}")

ok = 0
for json_path in json_files:
    nom = json_path.stem
    src = Path(IMAGES_SRC) / (nom + ".png")
    dst = Path(IMAGES_DST) / (nom + ".png")
    if src.exists():
        shutil.copy2(str(src), str(dst))
        ok += 1
        print(f"  ✅ {nom}.png")
    else:
        print(f"  ⚠ Introuvable : {nom}.png")

print(f"\n✅ {ok} images copiées vers data/input/")