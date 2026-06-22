"""
retrain_3features.py
Trains KNN with exactly 3 features. Run this AFTER build_cpi_features.py.
ALWAYS use this, NOT train_model.py.

Run: python retrain_3features.py
"""

import json, pickle, os
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import classification_report, confusion_matrix

BASE      = r"C:\Users\sushm\OneDrive\Desktop\cpi_project"
FEAT_FILE = os.path.join(BASE, "data", "features", "plant_features_db.json")
OUT_FILE  = os.path.join(BASE, "data", "model", "knn_model.pkl")

with open(FEAT_FILE) as f: data = json.load(f)

X, y, names = [], [], []
for p in data:
    X.append([p['sel_cpi_norm'], p['sel_area_pct'], p['pct_selective']])
    y.append(1 if p['label'] == 'Cardio' else 0)
    names.append(p['plant'])

X = np.array(X)
y = np.array(y)

print(f"Dataset: {len(X)} plants, {sum(y)} cardio, {len(y)-sum(y)} non-cardio")
print(f"Feature ranges:")
print(f"  sel_cpi_norm  : {X[:,0].min():.4f} → {X[:,0].max():.4f}")
print(f"  sel_area_pct  : {X[:,1].min():.4f} → {X[:,1].max():.4f}")
print(f"  pct_selective : {X[:,2].min():.4f} → {X[:,2].max():.4f}")

scaler   = StandardScaler()
X_scaled = scaler.fit_transform(X)

loo = LeaveOneOut()
knn = KNeighborsClassifier(n_neighbors=3)
y_true, y_pred = [], []
for tr, te in loo.split(X_scaled):
    knn.fit(X_scaled[tr], y[tr])
    y_pred.append(knn.predict(X_scaled[te])[0])
    y_true.append(y[te][0])

acc = sum(t==p for t,p in zip(y_true,y_pred))/len(y_true)
print(f"\nLOOCV Accuracy: {acc*100:.2f}%")
print(classification_report(y_true, y_pred, target_names=['Non-cardio','Cardio']))
print("Confusion matrix:")
cm = confusion_matrix(y_true, y_pred)
print(f"  TN={cm[0,0]}  FP={cm[0,1]}")
print(f"  FN={cm[1,0]}  TP={cm[1,1]}")

if acc < 0.90:
    print("\n⚠ WARNING: Accuracy below 90% — features may not be separating classes.")
    print("  Check that evidence scores are non-zero for most compounds.")

knn_final = KNeighborsClassifier(n_neighbors=3)
knn_final.fit(X_scaled, y)

with open(OUT_FILE, 'wb') as f:
    pickle.dump({
        'knn'            : knn_final,
        'scaler'         : scaler,
        'X_train_scaled' : X_scaled,
        'y_train'        : y,
        'plant_names'    : names,
        'feature_names'  : ['sel_cpi_norm','sel_area_pct','pct_selective'],
        'n_features'     : 3,
    }, f)
print(f"\n✓ Model saved → {OUT_FILE}")
print("  Scaler expects exactly 3 features ✓")
print("\nNext step: uvicorn src.api:app --reload --port 8000")
