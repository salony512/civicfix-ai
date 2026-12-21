# Run from the backend folder: python evaluate.py
# Photos go in ml/data/real/pothole, garbage and neither
from collections import Counter
from pathlib import Path
from PIL import Image, ImageOps
from app.model import predict

DATA = Path(__file__).resolve().parents[1] / "ml" / "data" / "real"
results = Counter()
for path in DATA.glob("*/*"):
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        continue
    photo = ImageOps.exif_transpose(Image.open(path))
    label, _ = predict(photo)
    results[(path.parent.name, label)] += 1

if not results:
    raise SystemExit(f"No photos found in {DATA}")
for (actual, predicted), n in sorted(results.items()):
    print(f"actual={actual:8} predicted={predicted:8} count={n}")
right = sum(n for (actual, predicted), n in results.items() if actual == predicted)
print(f"Correct: {right}/{sum(results.values())} ('unsure' counts as not correct)")
