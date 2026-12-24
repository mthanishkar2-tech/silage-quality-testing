"""
Silage vs Not-Silage Binary Classifier Training Script
Architecture: MobileNetV2 Transfer Learning
Classes: 0: not_silage, 1: silage
Exports: 
  - models/silage_binary_detector.pth (PyTorch state dict & metadata)
  - models/silage_binary_detector.pt  (TorchScript offline JIT model)
"""

import os
import time
import json
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms, models

def get_device():
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")

def build_model(num_classes=2):
    try:
        from torchvision.models import mobilenet_v2, MobileNet_V2_Weights
        weights = MobileNet_V2_Weights.DEFAULT
        model = mobilenet_v2(weights=weights)
    except Exception:
        model = models.mobilenet_v2(pretrained=True)
        
    num_ftrs = model.last_channel
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.2),
        nn.Linear(num_ftrs, 128),
        nn.ReLU(),
        nn.Dropout(p=0.3),
        nn.Linear(128, num_classes)
    )
    return model

def train_detector(dataset_dir="silage_detector_dataset", output_dir="models", epochs=10, batch_size=16, lr=1e-4):
    device = get_device()
    print(f"[Binary Detector] Using computation device: {device}")
    
    os.makedirs(output_dir, exist_ok=True)
    
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    full_dataset = datasets.ImageFolder(dataset_dir, transform=train_transform)
    classes = full_dataset.classes
    class_to_idx = full_dataset.class_to_idx
    print(f"[Dataset] Found classes: {class_to_idx}, Total images: {len(full_dataset)}")
    
    train_size = int(0.85 * len(full_dataset))
    val_size = len(full_dataset) - train_size
    train_data, val_data = random_split(full_dataset, [train_size, val_size], generator=torch.Generator().manual_seed(42))
    
    train_loader = DataLoader(train_data, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_data, batch_size=batch_size, shuffle=False, num_workers=0)
    
    model = build_model(num_classes=len(classes)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=2)
    
    best_acc = 0.0
    best_weights_path = os.path.join(output_dir, "silage_binary_detector.pth")
    torchscript_path = os.path.join(output_dir, "silage_binary_detector.pt")
    
    print("\n[Training] Starting Transfer Learning on MobileNetV2...")
    start_time = time.time()
    
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        running_corrects = 0
        total_train = 0
        
        for inputs, labels in train_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            _, preds = torch.max(outputs, 1)
            running_loss += loss.item() * inputs.size(0)
            running_corrects += torch.sum(preds == labels.data).item()
            total_train += inputs.size(0)
            
        epoch_loss = running_loss / total_train
        epoch_acc = running_corrects / total_train
        
        # Validation
        model.eval()
        val_loss = 0.0
        val_corrects = 0
        total_val = 0
        
        with torch.no_grad():
            for inputs, labels in val_loader:
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                _, preds = torch.max(outputs, 1)
                val_loss += loss.item() * inputs.size(0)
                val_corrects += torch.sum(preds == labels.data).item()
                total_val += inputs.size(0)
                
        val_epoch_loss = val_loss / total_val
        val_epoch_acc = val_corrects / total_val
        scheduler.step(val_epoch_acc)
        
        print(f"Epoch {epoch+1:02d}/{epochs:02d} | Train Loss: {epoch_loss:.4f} Acc: {epoch_acc*100:.1f}% | Val Loss: {val_epoch_loss:.4f} Val Acc: {val_epoch_acc*100:.1f}%")
        
        if val_epoch_acc >= best_acc:
            best_acc = val_epoch_acc
            # Save PyTorch State Dict & metadata
            torch.save({
                'model_state_dict': model.state_dict(),
                'classes': classes,
                'class_to_idx': class_to_idx,
                'val_accuracy': best_acc,
                'arch': 'mobilenet_v2'
            }, best_weights_path)
            
    print(f"\n[Finished] Best Val Accuracy: {best_acc*100:.2f}% in {time.time()-start_time:.1f}s")
    print(f"[Saved] Checkpoint saved to: {best_weights_path}")
    
    # Export to TorchScript for lightweight offline mobile inference
    print("\n[TorchScript] Exporting model to TorchScript (.pt format)...")
    model.eval()
    cpu_model = build_model(num_classes=len(classes))
    ckpt = torch.load(best_weights_path, map_location='cpu')
    cpu_model.load_state_dict(ckpt['model_state_dict'])
    cpu_model.eval()
    
    dummy_input = torch.randn(1, 3, 224, 224)
    traced_model = torch.jit.trace(cpu_model, dummy_input)
    traced_model.save(torchscript_path)
    print(f"[TorchScript] Saved JIT model to: {torchscript_path}")
    
    # Save label mapping metadata JSON
    meta_path = os.path.join(output_dir, "silage_binary_detector_meta.json")
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump({
            "classes": classes,
            "class_to_idx": class_to_idx,
            "accuracy": float(best_acc),
            "architecture": "MobileNetV2",
            "offline_torchscript": "silage_binary_detector.pt"
        }, f, indent=2)
    print(f"[Metadata] Saved mapping to: {meta_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=8, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=16, help="Batch size")
    parser.add_argument("--lr", type=float, default=1e-4, help="Learning rate")
    args = parser.parse_args()
    
    train_detector(
        dataset_dir="silage_detector_dataset",
        output_dir="models",
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr
    )
