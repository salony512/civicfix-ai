# Put photos in ml/data/train/<class> and ml/data/test/<class>; classes: garbage, neither, pothole
from pathlib import Path
import torch
from torchvision import datasets, models

HERE = Path(__file__).parent
weights = models.MobileNet_V3_Small_Weights.DEFAULT
load = lambda split: datasets.ImageFolder(HERE / "data" / split, weights.transforms())
train, test = load("train"), load("test")
net = models.mobilenet_v3_small(weights=weights)
for p in net.features.parameters():
    p.requires_grad = False  # transfer learning: keep what it already knows
net.classifier[3] = torch.nn.Linear(net.classifier[3].in_features, len(train.classes))
opt = torch.optim.Adam(net.classifier.parameters(), lr=1e-3)
for epoch in range(8):
    net.train()
    net.features.eval()
    for x, y in torch.utils.data.DataLoader(train, batch_size=16, shuffle=True):
        opt.zero_grad()
        torch.nn.functional.cross_entropy(net(x), y).backward()
        opt.step()
    net.eval()
    with torch.no_grad():
        right = sum((net(x).argmax(1) == y).sum().item() for x, y in torch.utils.data.DataLoader(test, 16))
    print(f"epoch {epoch + 1}: test accuracy {right / len(test):.2%}")
torch.save({"state": net.state_dict(), "classes": train.classes}, HERE / "model.pt")
