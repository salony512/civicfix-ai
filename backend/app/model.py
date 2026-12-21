from pathlib import Path
from PIL import Image

PATH = Path(__file__).resolve().parents[2] / "ml" / "model.pt"
_loaded = None

def predict(image: Image.Image):
    """Returns (label, confidence). 'unsure' if there is no trained model or confidence is low."""
    global _loaded
    if not PATH.exists():
        return "unsure", 0.0
    import torch
    from torchvision import models
    if _loaded is None:
        saved = torch.load(PATH, map_location="cpu")
        net = models.mobilenet_v3_small(num_classes=len(saved["classes"]))
        net.load_state_dict(saved["state"])
        _loaded = net.eval(), saved["classes"]
    net, classes = _loaded
    x = models.MobileNet_V3_Small_Weights.DEFAULT.transforms()(image.convert("RGB"))
    with torch.no_grad():
        confidence, i = net(x[None]).softmax(1).max(1)
    c = float(confidence)
    return (classes[int(i)] if c >= 0.7 else "unsure"), c
