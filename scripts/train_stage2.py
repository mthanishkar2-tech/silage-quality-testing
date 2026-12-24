# Smart Silage Stage 2 Dual-Head Training Script
import os, sys, csv, time, random
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
import numpy as np

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, BASE)

from modules.model_engine import SilageDualHeadNet

DATASET_DIR = os.path.join(BASE, 'silage_detector_dataset', 'silage')
SPLITS_DIR = os.path.join(BASE, 'data', 'splits')
CSV_PATH = os.path.join(BASE, 'data', 'silage_image_nutritional_dataset.csv')
OUTPUT_DIR = os.path.join(BASE, 'models')

GRADE_TO_IDX = {'good': 0, 'good silage': 0, 'average': 1, 'average silage': 1, 'poor': 2, 'poor silage': 2}

class SilageDataset(Dataset):
    def __init__(self, split_name, transform=None):
        self.transform = transform
        self.samples = []
        meta = {}
        with open(CSV_PATH, 'r', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                fn = row.get('Image_Filename', '').strip()
                gr = row.get('Visual_Grade', '').strip().lower()
                mp = float(row.get('Mold_Fungal_Contamination_Score_1to5', 1.0))
                if fn:
                    meta[fn] = (GRADE_TO_IDX.get(gr, 1), mp)
        split_path = os.path.join(SPLITS_DIR, f'{split_name}.txt')
        with open(split_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('silage/'):
                    fn = line.split('/', 1)[1]
                    img_path = os.path.join(DATASET_DIR, fn)
                    if os.path.exists(img_path) and fn in meta:
                        grade_idx, mold_score = meta[fn]
                        self.samples.append((img_path, grade_idx, mold_score))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img_path, grade_idx, mold_score = self.samples[idx]
        img = Image.open(img_path).convert('RGB')
        if self.transform:
            img = self.transform(img)
        return img, torch.tensor(grade_idx, dtype=torch.long), torch.tensor(mold_score, dtype=torch.float32)

def train():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f'[Stage-2 Training] Device: {device}')
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    train_ds = SilageDataset('train', transform=train_transform)
    val_ds = SilageDataset('val', transform=val_transform)
    print(f'[Dataset] Loaded {len(train_ds)} train samples, {len(val_ds)} validation samples')
    train_loader = DataLoader(train_ds, batch_size=16, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=16, shuffle=False, num_workers=0)

    model = SilageDualHeadNet().to(device)
    ce_loss_fn = nn.CrossEntropyLoss()
    mse_loss_fn = nn.SmoothL1Loss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-4, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=20)

    best_val_acc = 0.0
    best_val_loss = float('inf')
    best_state_dict = None
    epochs = 20
    print(f'[Training] Training for {epochs} epochs...')
    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0.0
        train_correct = 0
        total_train = 0
        for imgs, grades, molds in train_loader:
            imgs, grades, molds = imgs.to(device), grades.to(device), molds.to(device)
            optimizer.zero_grad()
            grade_logits, mold_preds = model(imgs)
            l_ce = ce_loss_fn(grade_logits, grades)
            l_mse = mse_loss_fn(mold_preds, molds)
            loss = l_ce + 0.5 * l_mse
            loss.backward()
            optimizer.step()
            train_loss += loss.item() * imgs.size(0)
            preds = torch.argmax(grade_logits, dim=1)
            train_correct += (preds == grades).sum().item()
            total_train += imgs.size(0)
        scheduler.step()

        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_mold_ae = 0.0
        total_val = 0
        with torch.no_grad():
            for imgs, grades, molds in val_loader:
                imgs, grades, molds = imgs.to(device), grades.to(device), molds.to(device)
                grade_logits, mold_preds = model(imgs)
                l_ce = ce_loss_fn(grade_logits, grades)
                l_mse = mse_loss_fn(mold_preds, molds)
                loss = l_ce + 0.5 * l_mse
                val_loss += loss.item() * imgs.size(0)
                preds = torch.argmax(grade_logits, dim=1)
                val_correct += (preds == grades).sum().item()
                val_mold_ae += torch.abs(mold_preds - molds).sum().item()
                total_val += imgs.size(0)
        train_acc = train_correct / total_train
        val_acc = val_correct / total_val
        val_mae = val_mold_ae / total_val
        val_epoch_loss = val_loss / total_val
        print(f'Epoch {epoch:02d}/{epochs:02d} | Train Acc: {train_acc*100:.1f}% | Val Acc: {val_acc*100:.1f}% | Val Mold MAE: {val_mae:.3f} | Val Loss: {val_epoch_loss:.4f}')
        if val_acc > best_val_acc or (val_acc == best_val_acc and val_epoch_loss < best_val_loss):
            best_val_acc = val_acc
            best_val_loss = val_epoch_loss
            best_state_dict = {k: v.cpu() for k, v in model.state_dict().items()}

    print(f'\n[Training Done] Best Validation Accuracy: {best_val_acc*100:.1f}%, Best Val Loss: {best_val_loss:.4f}')
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    pth_path = os.path.join(OUTPUT_DIR, 'silage_dualhead_model.pth')
    torch.save(best_state_dict, pth_path)
    print(f'Saved PyTorch Weights: {pth_path}')

    model.load_state_dict(best_state_dict)
    model.eval()
    example_input = torch.randn(1, 3, 224, 224).to(device)
    traced_model = torch.jit.trace(model, example_input)
    pt_path = os.path.join(OUTPUT_DIR, 'silage_dualhead_mobile_offline.pt')
    traced_model.save(pt_path)
    print(f'Saved TorchScript Model: {pt_path}')

if __name__ == '__main__':
    train()
