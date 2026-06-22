"""
train_cnn.py — PhytoCardio AI · 1D CNN Trainer
================================================
Trains a 1D CNN on the same 3 features used by KNN:
    sel_cpi_norm, sel_area, pct_sel  →  label (Cardio=1 / Non-cardio=0)

Outputs
-------
  data/model/cnn_model.pt        ← PyTorch weights
  data/model/cnn_scaler.pkl      ← same StandardScaler as KNN (or retrained)
  data/model/cnn_model_info.json ← architecture + accuracy report

Usage
-----
  cd C:\\Users\\sushm\\OneDrive\\Desktop\\cpi_project
  python train_cnn.py

Requires
--------
  pip install torch scikit-learn numpy
  (GPU will be used automatically if CUDA is available)
"""

import os, json, pickle, time
import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (accuracy_score, classification_report,
                              confusion_matrix, roc_auc_score)
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT_FILE  = os.path.join(BASE, 'data', 'features', 'plant_features_db.json')
KNN_FILE   = os.path.join(BASE, 'data', 'model', 'knn_model.pkl')
OUT_MODEL  = os.path.join(BASE, 'data', 'model', 'cnn_model.pt')
OUT_SCALER = os.path.join(BASE, 'data', 'model', 'cnn_scaler.pkl')
OUT_INFO   = os.path.join(BASE, 'data', 'model', 'cnn_model_info.json')

# ── Config ────────────────────────────────────────────────────────────────────
FEATURES = ['sel_cpi_norm', 'sel_area_pct', 'pct_selective']
LABEL_COL   = 'label'
LABEL_MAP   = {'Cardio': 1, 'Non-cardio': 0}
EPOCHS      = 200
LR          = 1e-3
BATCH_SIZE  = 16
PATIENCE    = 30          # early stopping patience
N_FOLDS     = 5           # cross-validation folds
RANDOM_SEED = 42

torch.manual_seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"\n{'='*55}")
print(f"PhytoCardio AI — 1D CNN Trainer")
print(f"Device : {DEVICE}")
if DEVICE.type == 'cuda':
    print(f"GPU    : {torch.cuda.get_device_name(0)}")
print(f"{'='*55}\n")

# ── Load data ─────────────────────────────────────────────────────────────────
print("Loading plant_features_db.json ...")
with open(FEAT_FILE, encoding='utf-8') as f:
    feat_data = json.load(f)
print("Sample record:")
print(feat_data[0])
records = []
for p in feat_data:
    lbl_raw = str(p.get(LABEL_COL, '')).strip().lower()

    if lbl_raw in ['cardio', '1']:
        lbl = 1
    elif lbl_raw in ['non-cardio', 'noncardio', '0']:
        lbl = 0
    else:
        continue

    try:
        row = [float(p[f]) for f in FEATURES]
        records.append(row + [lbl])
    except (KeyError, ValueError, TypeError):
        continue

if not records:
    raise ValueError("No valid records found. Check FEATURES and LABEL_COL names.")

data  = np.array(records, dtype=np.float32)
X_all = data[:, :-1]
y_all = data[:,  -1].astype(np.int64)

n_cardio    = int(y_all.sum())
n_noncardio = len(y_all) - n_cardio
print(f"Dataset    : {len(y_all)} samples  "
      f"(Cardio={n_cardio}, Non-cardio={n_noncardio})")
print(f"Features   : {FEATURES}\n")

if len(y_all) < 10:
    raise ValueError(f"Only {len(y_all)} samples — too few to train. "
                     "Check plant_features_db.json has 'label' field.")

# ── 1D CNN architecture ───────────────────────────────────────────────────────
# Input shape: (batch, 1, 3)  — 1 channel, 3 time-steps (one per feature)
# The conv layer learns weighted combinations of the 3 features before
# the FC classifier, which is the main advantage over a plain MLP for
# structured tabular data with small feature counts.
class PhytoCNN(nn.Module):
    def __init__(self, n_features: int = 3, n_classes: int = 2):
        super().__init__()
        self.conv_block = nn.Sequential(
            # Conv1: learns local feature interactions
            nn.Conv1d(in_channels=1, out_channels=32, kernel_size=2, padding=1),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.Dropout(0.3),
            # Conv2: deeper feature representation
            nn.Conv1d(in_channels=32, out_channels=64, kernel_size=2, padding=1),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.3),
        )
        # After two Conv1d(kernel=2, pad=1) on input length 3:
        #   length after conv1 = 3 + 2*1 - 2 + 1 = 4
        #   length after conv2 = 4 + 2*1 - 2 + 1 = 5
        # → flatten = 64 * 5 = 320
        self.flatten_size = self._get_flatten_size(n_features)
        self.fc_block = nn.Sequential(
            nn.Linear(self.flatten_size, 128),
            nn.ReLU(),
            nn.Dropout(0.4),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, n_classes),
        )

    def _get_flatten_size(self, n_features):
        """Dynamically compute flatten size so architecture is robust."""
        with torch.no_grad():
            dummy = torch.zeros(1, 1, n_features)
            out   = self.conv_block(dummy)
            return int(out.numel())

    def forward(self, x):
        # x: (batch, n_features) → reshape to (batch, 1, n_features)
        x = x.unsqueeze(1)
        x = self.conv_block(x)
        x = x.view(x.size(0), -1)   # flatten
        return self.fc_block(x)


def count_params(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)

# ── Training helpers ──────────────────────────────────────────────────────────
def train_one_epoch(model, loader, criterion, optimizer):
    model.train()
    total_loss = correct = total = 0
    for Xb, yb in loader:
        Xb, yb = Xb.to(DEVICE), yb.to(DEVICE)
        optimizer.zero_grad()
        logits = model(Xb)
        loss   = criterion(logits, yb)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * len(yb)
        correct    += (logits.argmax(1) == yb).sum().item()
        total      += len(yb)
    return total_loss / total, correct / total


@torch.no_grad()
def evaluate(model, loader, criterion):
    model.eval()
    total_loss = correct = total = 0
    all_preds, all_probs, all_labels = [], [], []
    for Xb, yb in loader:
        Xb, yb = Xb.to(DEVICE), yb.to(DEVICE)
        logits = model(Xb)
        loss   = criterion(logits, yb)
        probs  = torch.softmax(logits, dim=1)[:, 1]
        preds  = logits.argmax(1)
        total_loss += loss.item() * len(yb)
        correct    += (preds == yb).sum().item()
        total      += len(yb)
        all_preds.extend(preds.cpu().numpy())
        all_probs.extend(probs.cpu().numpy())
        all_labels.extend(yb.cpu().numpy())
    return (total_loss / total, correct / total,
            np.array(all_preds), np.array(all_probs), np.array(all_labels))


def train_full(X_tr, y_tr, X_val, y_val, scaler, verbose=True):
    """Train one CNN instance with early stopping. Returns (model, history)."""
    X_tr_sc  = scaler.transform(X_tr).astype(np.float32)
    X_val_sc = scaler.transform(X_val).astype(np.float32)

    tr_ds  = TensorDataset(torch.tensor(X_tr_sc),  torch.tensor(y_tr))
    val_ds = TensorDataset(torch.tensor(X_val_sc), torch.tensor(y_val))
    tr_loader  = DataLoader(tr_ds,  batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=len(val_ds))

    model     = PhytoCNN(n_features=X_tr.shape[1]).to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LR, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
                    optimizer, mode='min', patience=10, factor=0.5)
                    

    best_val_loss = float('inf')
    best_state    = None
    patience_cnt  = 0
    history       = {'tr_loss': [], 'val_loss': [], 'tr_acc': [], 'val_acc': []}

    for epoch in range(1, EPOCHS + 1):
        tr_loss,  tr_acc  = train_one_epoch(model, tr_loader, criterion, optimizer)
        val_loss, val_acc, _, _, _ = evaluate(model, val_loader, criterion)
        scheduler.step(val_loss)

        history['tr_loss'].append(round(tr_loss,  4))
        history['val_loss'].append(round(val_loss, 4))
        history['tr_acc'].append(round(tr_acc,   4))
        history['val_acc'].append(round(val_acc,  4))

        if verbose and epoch % 20 == 0:
            print(f"  Epoch {epoch:3d}/{EPOCHS}  "
                  f"tr_loss={tr_loss:.4f}  tr_acc={tr_acc:.3f}  "
                  f"val_loss={val_loss:.4f}  val_acc={val_acc:.3f}")

        if val_loss < best_val_loss - 1e-5:
            best_val_loss = val_loss
            best_state    = {k: v.cpu().clone() for k, v in model.state_dict().items()}
            patience_cnt  = 0
        else:
            patience_cnt += 1
            if patience_cnt >= PATIENCE:
                if verbose:
                    print(f"  Early stop at epoch {epoch} (patience={PATIENCE})")
                break

    model.load_state_dict(best_state)
    return model, history

# ── Cross-validation ──────────────────────────────────────────────────────────
print(f"{'─'*55}")
print(f"5-Fold Stratified Cross-Validation")
print(f"{'─'*55}")

skf        = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=RANDOM_SEED)
fold_accs  = []
fold_aucs  = []

for fold, (tr_idx, val_idx) in enumerate(skf.split(X_all, y_all), 1):
    X_tr, X_val = X_all[tr_idx], X_all[val_idx]
    y_tr, y_val = y_all[tr_idx], y_all[val_idx]

    scaler_fold = StandardScaler().fit(X_tr)
    model_fold, _ = train_full(X_tr, y_tr, X_val, y_val,
                               scaler_fold, verbose=False)

    X_val_sc   = scaler_fold.transform(X_val).astype(np.float32)
    val_ds     = TensorDataset(torch.tensor(X_val_sc), torch.tensor(y_val))
    val_loader = DataLoader(val_ds, batch_size=len(val_ds))
    criterion  = nn.CrossEntropyLoss()

    _, acc, preds, probs, labels = evaluate(model_fold, val_loader, criterion)
    try:
        auc = roc_auc_score(labels, probs)
    except Exception:
        auc = float('nan')

    fold_accs.append(acc)
    fold_aucs.append(auc)
    print(f"  Fold {fold}: acc={acc:.4f}  AUC={auc:.4f}")

mean_acc = np.mean(fold_accs)
std_acc  = np.std(fold_accs)
mean_auc = np.nanmean(fold_aucs)
print(f"\n  CV Accuracy : {mean_acc:.4f} ± {std_acc:.4f}")
print(f"  CV AUC      : {mean_auc:.4f}")

# ── Compare against KNN ───────────────────────────────────────────────────────
knn_cv_acc = None
if os.path.exists(KNN_FILE):
    print(f"\n{'─'*55}")
    print("Comparing against saved KNN model ...")
    try:
        from sklearn.neighbors import KNeighborsClassifier
        with open(KNN_FILE, 'rb') as f:
            knn_data = pickle.load(f)
        knn_model  = knn_data['knn']
        knn_scaler = knn_data['scaler']

        knn_fold_accs = []
        for tr_idx, val_idx in skf.split(X_all, y_all):
            X_tr_sc  = knn_scaler.transform(X_all[tr_idx])
            X_val_sc = knn_scaler.transform(X_all[val_idx])
            knn_model.fit(X_tr_sc, y_all[tr_idx])
            preds = knn_model.predict(X_val_sc)
            knn_fold_accs.append(accuracy_score(y_all[val_idx], preds))

        knn_cv_acc = np.mean(knn_fold_accs)
        print(f"  KNN CV Accuracy : {knn_cv_acc:.4f} ± {np.std(knn_fold_accs):.4f}")
        print(f"  CNN CV Accuracy : {mean_acc:.4f} ± {std_acc:.4f}")
        delta = mean_acc - knn_cv_acc
        winner = "CNN" if delta > 0 else "KNN"
        print(f"  Δ = {delta:+.4f}  →  {winner} wins")
    except Exception as e:
        print(f"  Could not load KNN for comparison: {e}")

# ── Train final model on ALL data ─────────────────────────────────────────────
print(f"\n{'─'*55}")
print("Training final CNN on full dataset ...")
X_tr_f, X_val_f, y_tr_f, y_val_f = train_test_split(
    X_all, y_all, test_size=0.15, stratify=y_all, random_state=RANDOM_SEED)

final_scaler = StandardScaler().fit(X_tr_f)
final_model, history = train_full(X_tr_f, y_tr_f, X_val_f, y_val_f,
                                  final_scaler, verbose=True)

# Final holdout evaluation
X_val_sc   = final_scaler.transform(X_val_f).astype(np.float32)
val_ds     = TensorDataset(torch.tensor(X_val_sc), torch.tensor(y_val_f))
val_loader = DataLoader(val_ds, batch_size=len(val_ds))
criterion  = nn.CrossEntropyLoss()
_, heldout_acc, heldout_preds, heldout_probs, heldout_labels = \
    evaluate(final_model, val_loader, criterion)

print(f"\n  Held-out accuracy : {heldout_acc:.4f}")
print(f"\n  Classification report (held-out):")
print(classification_report(heldout_labels, heldout_preds,
                             target_names=['Non-cardio', 'Cardio']))
print(f"  Confusion matrix:")
cm = confusion_matrix(heldout_labels, heldout_preds)
print(f"    TN={cm[0,0]}  FP={cm[0,1]}")
print(f"    FN={cm[1,0]}  TP={cm[1,1]}")

# ── Save model + scaler ───────────────────────────────────────────────────────
os.makedirs(os.path.dirname(OUT_MODEL), exist_ok=True)

torch.save({
    'model_state_dict': final_model.state_dict(),
    'n_features':       X_all.shape[1],
    'n_classes':        2,
    'feature_names':    FEATURES,
    'label_map':        LABEL_MAP,
}, OUT_MODEL)

with open(OUT_SCALER, 'wb') as f:
    pickle.dump(final_scaler, f)

# ── Save info/report ──────────────────────────────────────────────────────────
info = {
    "model":           "1D CNN (PhytoCNN)",
    "framework":       f"PyTorch {torch.__version__}",
    "device_trained":  str(DEVICE),
    "n_samples":       len(y_all),
    "n_cardio":        n_cardio,
    "n_noncardio":     n_noncardio,
    "features":        FEATURES,
    "architecture": {
        "conv1":  "Conv1d(1→32, k=2) + BN + ReLU + Dropout(0.3)",
        "conv2":  "Conv1d(32→64, k=2) + BN + ReLU + Dropout(0.3)",
        "fc1":    "Linear(→128) + ReLU + Dropout(0.4)",
        "fc2":    "Linear(128→64) + ReLU + Dropout(0.3)",
        "out":    "Linear(64→2)",
        "params": count_params(final_model),
    },
    "training": {
        "epochs":      EPOCHS,
        "lr":          LR,
        "batch_size":  BATCH_SIZE,
        "early_stop_patience": PATIENCE,
        "optimizer":   "Adam + weight_decay=1e-4",
        "scheduler":   "ReduceLROnPlateau(patience=10, factor=0.5)",
    },
    "cv_results": {
        "n_folds":          N_FOLDS,
        "cnn_cv_acc_mean":  round(float(mean_acc),  4),
        "cnn_cv_acc_std":   round(float(std_acc),   4),
        "cnn_cv_auc_mean":  round(float(mean_auc),  4),
        "knn_cv_acc_mean":  round(float(knn_cv_acc), 4) if knn_cv_acc is not None else None,
        "winner":           ("CNN" if knn_cv_acc is None or mean_acc >= knn_cv_acc else "KNN"),
    },
    "heldout_results": {
        "accuracy":         round(float(heldout_acc), 4),
        "confusion_matrix": cm.tolist(),
    },
    "output_files": {
        "model":  OUT_MODEL,
        "scaler": OUT_SCALER,
    },
}

with open(OUT_INFO, 'w', encoding='utf-8') as f:
    json.dump(info, f, indent=2)

print(f"\n{'='*55}")
print(f"  Saved model  → {OUT_MODEL}")
print(f"  Saved scaler → {OUT_SCALER}")
print(f"  Saved report → {OUT_INFO}")
print(f"\n  CNN CV Acc  : {mean_acc:.4f} ± {std_acc:.4f}")
if knn_cv_acc:
    print(f"  KNN CV Acc  : {knn_cv_acc:.4f}")
    print(f"  Winner      : {'CNN 🏆' if mean_acc >= knn_cv_acc else 'KNN 🏆'}")
print(f"{'='*55}")
print("""
To use CNN in api.py, add this loader alongside the KNN loader:

    import torch
    from train_cnn import PhytoCNN   # or copy the class into api.py

    _cnn_data   = torch.load('data/model/cnn_model.pt', map_location='cpu')
    CNN_MODEL   = PhytoCNN(n_features=3)
    CNN_MODEL.load_state_dict(_cnn_data['model_state_dict'])
    CNN_MODEL.eval()

    with open('data/model/cnn_scaler.pkl','rb') as f:
        CNN_SCALER = pickle.load(f)

Then in predict_core(), replace the KNN predict block with:
    X_t   = torch.tensor(CNN_SCALER.transform(X).astype('float32'))
    with torch.no_grad():
        logits = CNN_MODEL(X_t)
    pred  = logits.argmax(1).item()
    proba = torch.softmax(logits, dim=1)[0].numpy()
""")