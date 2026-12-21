# Run from the backend folder: python test_image.py road.jpg
import sys
from PIL import Image, ImageOps
from app.model import predict

if len(sys.argv) != 2:
    sys.exit("Usage: python test_image.py <photo>")
photo = ImageOps.exif_transpose(Image.open(sys.argv[1]))
label, confidence = predict(photo)
print(f"Prediction: {label}, confidence: {confidence:.0%}")
