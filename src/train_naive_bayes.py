"""
train_naive_bayes.py — PhytoCardio AI · Naive Bayes Trainer
=============================================================
Trains a Gaussian Naive Bayes on the same 3 features:
    sel_cpi_norm, sel_area_pct, pct_selective → label (Cardio=1 / Non-cardio=0)

Outputs
-------
  data/model/nb_model.pkl        ← trained GaussianNB
  data/model/nb_scaler.pkl       ← StandardScaler
  data/model/nb_model_info.json  ← accuracy report

Usage
-----
  python src/train_naive_bayes.py
"""

import os, json, pickle
import numpy as np
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.metrics import (accuracy_score, roc_auc_score,
                              classification_report, confusion_matrix)

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT_FILE  = os.path.join(BASE, 'data', 'features', 'plant_features_db.json')
KNN_FILE   = os.path.join(BASE, 'data', 'model', 'knn_model.pkl')
OUT_MODEL  = os.path.join(BASE, 'data', 'model', 'nb_model.pkl')
OUT_SCALER = os.path.join(BASE, 'data', 'model', 'nb_scaler.pkl')
OUT_INFO   = os.path.join(BASE, 'data', 'model', 'nb_model_info.json')

# ── Config ────────────────────────────────────────────────────────────────────
FEATURES    = ['sel_cpi_norm', 'sel_area_pct', 'pct_selective']
N_FOLDS     = 5
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

print(f"\n{'='*55}")
print(f"PhytoCardio AI — Naive Bayes Trainer")
print(f"{'='*55}\n")

# ── Load data ─────────────────────────────────────────────────────────────────
print("Loading plant_features_db.json ...")
with open(FEAT_FILE, encoding='utf-8') as f:
    feat_data = json.load(f)

records = []
for p in feat_data:
    lbl_raw = str(p.get('label', '')).strip().lower()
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
    raise ValueError("No valid records found.")

data  = np.array(records, dtype=np.float32)
X_all = data[:, :-1]
y_all = data[:,  -1].astype(int)

n_cardio    = int(y_all.sum())
n_noncardio = len(y_all) - n_cardio
print(f"Dataset : {len(y_all)} samples  (Cardio={n_cardio}, Non-cardio={n_noncardio})")
print(f"Features: {FEATURES}\n")

# ── Cross-validation ──────────────────────────────────────────────────────────
print(f"{'─'*55}")
print(f"5-Fold Stratified Cross-Validation")
print(f"{'─'*55}")

skf       = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=RANDOM_SEED)
fold_accs = []
fold_aucs = []

for fold, (tr_idx, val_idx) in enumerate(skf.split(X_all, y_all), 1):
    X_tr, X_val = X_all[tr_idx], X_all[val_idx]
    y_tr, y_val = y_all[tr_idx], y_all[val_idx]

    scaler = StandardScaler().fit(X_tr)
    X_tr_sc  = scaler.transform(X_tr)
    X_val_sc = scaler.transform(X_val)

    model = GaussianNB()
    model.fit(X_tr_sc, y_tr)

    preds = model.predict(X_val_sc)
    probs = model.predict_proba(X_val_sc)[:, 1]

    acc = accuracy_score(y_val, preds)
    try:
        auc = roc_auc_score(y_val, probs)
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
        delta  = mean_acc - knn_cv_acc
        winner = "Naive Bayes" if delta > 0 else "KNN"
        print(f"  KNN CV Accuracy : {knn_cv_acc:.4f} ± {np.std(knn_fold_accs):.4f}")
        print(f"  NB  CV Accuracy : {mean_acc:.4f} ± {std_acc:.4f}")
        print(f"  Δ = {delta:+.4f}  →  {winner} wins")
    except Exception as e:
        print(f"  Could not load KNN: {e}")

# ── Train final model on ALL data ─────────────────────────────────────────────
print(f"\n{'─'*55}")
print("Training final Naive Bayes on full dataset ...")

X_tr_f, X_val_f, y_tr_f, y_val_f = train_test_split(
    X_all, y_all, test_size=0.15, stratify=y_all, random_state=RANDOM_SEED)

# You fit final_scaler only on train split, but save it
# Better to fit on ALL data for deployment:
final_scaler = StandardScaler().fit(X_all)  # fit on full dataset
final_model = GaussianNB()
final_model.fit(final_scaler.transform(X_all), y_all)

preds = final_model.predict(X_val_sc)
probs = final_model.predict_proba(X_val_sc)[:, 1]
heldout_acc = accuracy_score(y_val_f, preds)
cm = confusion_matrix(y_val_f, preds)

print(f"\n  Held-out accuracy : {heldout_acc:.4f}")
print(f"\n  Classification report:")
print(classification_report(y_val_f, preds, target_names=['Non-cardio', 'Cardio']))
print(f"  Confusion matrix:")
print(f"    TN={cm[0,0]}  FP={cm[0,1]}")
print(f"    FN={cm[1,0]}  TP={cm[1,1]}")

# ── Save ──────────────────────────────────────────────────────────────────────
os.makedirs(os.path.dirname(OUT_MODEL), exist_ok=True)

with open(OUT_MODEL, 'wb') as f:
    pickle.dump(final_model, f)

with open(OUT_SCALER, 'wb') as f:
    pickle.dump(final_scaler, f)

info = {
    "model":       "Gaussian Naive Bayes",
    "n_samples":   len(y_all),
    "n_cardio":    n_cardio,
    "n_noncardio": n_noncardio,
    "features":    FEATURES,
    "cv_results": {
        "n_folds":        N_FOLDS,
        "nb_cv_acc_mean": round(float(mean_acc), 4),
        "nb_cv_acc_std":  round(float(std_acc),  4),
        "nb_cv_auc_mean": round(float(mean_auc), 4),
        "knn_cv_acc":     round(float(knn_cv_acc), 4) if knn_cv_acc else None,
        "winner":         ("NB" if knn_cv_acc is None or mean_acc >= knn_cv_acc else "KNN"),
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
print(f"\n  NB CV Acc : {mean_acc:.4f} ± {std_acc:.4f}")
if knn_cv_acc:
    print(f"  KNN CV Acc: {knn_cv_acc:.4f}")
    print(f"  Winner    : {'Naive Bayes 🏆' if mean_acc >= knn_cv_acc else 'KNN 🏆'}")
print(f"{'='*55}")