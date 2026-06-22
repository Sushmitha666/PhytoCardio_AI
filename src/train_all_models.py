"""
train_all_models.py — Retrain all 4 PhytoCardio models consistently
Run: python src/train_all_models.py
"""
import os, json, pickle
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneOut, StratifiedKFold
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report

BASE      = r"C:\Users\sushm\OneDrive\Desktop\cpi_project"
FEAT_FILE = os.path.join(BASE, "data", "features", "plant_features_db.json")
MODEL_DIR = os.path.join(BASE, "data", "model")
os.makedirs(MODEL_DIR, exist_ok=True)

# ── SAME 3 FEATURES FOR ALL MODELS ──────────────────────────────────
FEATURES = ["sel_cpi_norm", "sel_area_pct", "pct_selective"]

print("="*55)
print("PhytoCardio AI — Unified Model Trainer")
print("="*55)

# ── Load data ────────────────────────────────────────────────────────
with open(FEAT_FILE, encoding="utf-8") as f:
    data = json.load(f)

X, y, names = [], [], []
for d in data:
    lbl = str(d.get("label","")).strip().lower()
    if lbl in ["cardio","1"]: lbl=1
    elif lbl in ["non-cardio","noncardio","0"]: lbl=0
    else: continue
    try:
        X.append([float(d[f]) for f in FEATURES])
        y.append(lbl)
        names.append(d.get("plant", d.get("plant_name","")))
    except: continue

X = np.array(X, dtype=np.float32)
y = np.array(y, dtype=np.int64)
n_cardio = int(y.sum())
print(f"\nDataset: {len(y)} plants ({n_cardio} Cardio, {len(y)-n_cardio} Non-cardio)")
print(f"Features: {FEATURES}\n")

# ── Shared scaler (fit on ALL data for deployment) ───────────────────
scaler = StandardScaler().fit(X)
X_sc   = scaler.transform(X)

# ════════════════════════════════════════════════════════
# 1. KNN — LOOCV
# ════════════════════════════════════════════════════════
print("─"*55)
print("1. KNN k=3 — LOOCV")
print("─"*55)
knn = KNeighborsClassifier(n_neighbors=3)
loo = LeaveOneOut()
y_true, y_pred = [], []
wrong = []
for tr, te in loo.split(X_sc):
    knn.fit(X_sc[tr], y[tr])
    pred = knn.predict(X_sc[te])[0]
    y_true.append(y[te][0]); y_pred.append(pred)
    if pred != y[te][0]:
        wrong.append(f"  {names[te[0]]}: true={'Cardio' if y[te][0]==1 else 'Non-cardio'} pred={'Cardio' if pred==1 else 'Non-cardio'}")

knn_acc = accuracy_score(y_true, y_pred)
print(f"LOOCV Accuracy : {knn_acc*100:.2f}%  ({len(y)-len(wrong)}/{len(y)} correct)")
if wrong:
    print("Misclassified:"); [print(w) for w in wrong]
print(classification_report(y_true, y_pred, target_names=["Non-cardio","Cardio"]))

# Train final KNN on all data
knn.fit(X_sc, y)
with open(os.path.join(MODEL_DIR,"knn_model.pkl"),"wb") as f:
    pickle.dump({"knn":{"knn":knn,"scaler":scaler,
                        "X_train_scaled":X_sc,"y_train":y,
                        "plant_names":names,"feature_names":FEATURES},
                 "scaler":scaler}, f)
print("✓ KNN saved\n")

# ════════════════════════════════════════════════════════
# 2. Naive Bayes — 5-fold CV
# ════════════════════════════════════════════════════════
print("─"*55)
print("2. Naive Bayes — 5-Fold CV")
print("─"*55)
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
nb_accs, nb_aucs = [], []
for fold,(tr,va) in enumerate(skf.split(X_sc,y),1):
    nb = GaussianNB()
    nb.fit(X_sc[tr], y[tr])
    preds = nb.predict(X_sc[va])
    probs = nb.predict_proba(X_sc[va])[:,1]
    acc = accuracy_score(y[va], preds)
    try: auc = roc_auc_score(y[va], probs)
    except: auc = float("nan")
    nb_accs.append(acc); nb_aucs.append(auc)
    print(f"  Fold {fold}: acc={acc:.4f}  AUC={auc:.4f}")

print(f"CV Accuracy: {np.mean(nb_accs):.4f} ± {np.std(nb_accs):.4f}")
print(f"CV AUC     : {np.nanmean(nb_aucs):.4f}")

nb_final = GaussianNB()
nb_final.fit(X_sc, y)
with open(os.path.join(MODEL_DIR,"nb_model.pkl"),"wb") as f:
    pickle.dump(nb_final, f)
with open(os.path.join(MODEL_DIR,"nb_scaler.pkl"),"wb") as f:
    pickle.dump(scaler, f)
print("✓ Naive Bayes saved\n")

# ════════════════════════════════════════════════════════
# 3. CNN — 5-fold CV
# ════════════════════════════════════════════════════════
print("─"*55)
print("3. 1D CNN — 5-Fold CV")
print("─"*55)

class PhytoCNN(nn.Module):
    def __init__(self, n_features=3, n_classes=2):
        super().__init__()
        self.conv_block = nn.Sequential(
            nn.Conv1d(1,32,kernel_size=2,padding=1),
            nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.3),
            nn.Conv1d(32,64,kernel_size=2,padding=1),
            nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.3),
        )
        with torch.no_grad():
            self.flat = int(self.conv_block(torch.zeros(1,1,n_features)).numel())
        self.fc_block = nn.Sequential(
            nn.Linear(self.flat,128), nn.ReLU(), nn.Dropout(0.4),
            nn.Linear(128,64),       nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(64,n_classes)
        )
    def forward(self,x):
        x=x.unsqueeze(1); x=self.conv_block(x)
        return self.fc_block(x.view(x.size(0),-1))

def train_cnn(X_tr, y_tr, X_va, y_va, epochs=300, patience=30):
    model = PhytoCNN()
    opt   = optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    sch   = optim.lr_scheduler.ReduceLROnPlateau(opt, patience=10, factor=0.5)
    loss_fn = nn.CrossEntropyLoss()
    best_loss, best_state, wait = float("inf"), None, 0
    Xt = torch.tensor(X_tr); yt = torch.tensor(y_tr)
    Xv = torch.tensor(X_va); yv = torch.tensor(y_va)
    for ep in range(epochs):
        model.train()
        opt.zero_grad()
        loss = loss_fn(model(Xt), yt)
        loss.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            vl = loss_fn(model(Xv), yv).item()
        sch.step(vl)
        if vl < best_loss - 1e-5:
            best_loss = vl
            best_state = {k:v.clone() for k,v in model.state_dict().items()}
            wait = 0
        else:
            wait += 1
            if wait >= patience: break
    model.load_state_dict(best_state)
    return model

cnn_accs, cnn_aucs = [], []
for fold,(tr,va) in enumerate(skf.split(X_sc,y),1):
    m = train_cnn(X_sc[tr].astype(np.float32), y[tr],
                  X_sc[va].astype(np.float32), y[va])
    m.eval()
    with torch.no_grad():
        logits = m(torch.tensor(X_sc[va].astype(np.float32)))
        preds  = logits.argmax(1).numpy()
        probs  = torch.softmax(logits,1)[:,1].numpy()
    acc = accuracy_score(y[va], preds)
    try: auc = roc_auc_score(y[va], probs)
    except: auc = float("nan")
    cnn_accs.append(acc); cnn_aucs.append(auc)
    print(f"  Fold {fold}: acc={acc:.4f}  AUC={auc:.4f}")

print(f"CV Accuracy: {np.mean(cnn_accs):.4f} ± {np.std(cnn_accs):.4f}")

cnn_final = train_cnn(X_sc.astype(np.float32), y,
                      X_sc.astype(np.float32), y, epochs=300, patience=50)
torch.save({"model_state_dict":cnn_final.state_dict(),"n_features":3,"n_classes":2},
           os.path.join(MODEL_DIR,"cnn_model.pt"))
with open(os.path.join(MODEL_DIR,"cnn_scaler.pkl"),"wb") as f:
    pickle.dump(scaler, f)
print("✓ CNN saved\n")

# ════════════════════════════════════════════════════════
# 4. CNN+LSTM — 5-fold CV
# ════════════════════════════════════════════════════════
print("─"*55)
print("4. CNN+LSTM — 5-Fold CV")
print("─"*55)

class CNNLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Conv1d(1,16,kernel_size=2)
        self.relu = nn.ReLU()
        self.lstm = nn.LSTM(input_size=16,hidden_size=32,batch_first=True)
        self.fc   = nn.Linear(32,2)
    def forward(self,x):
        x=x.unsqueeze(1); x=self.relu(self.conv(x))
        x=x.permute(0,2,1); out,_=self.lstm(x)
        return self.fc(out[:,-1,:])

def train_lstm(X_tr, y_tr, X_va, y_va, epochs=300, patience=30):
    model   = CNNLSTM()
    opt     = optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()
    best_loss, best_state, wait = float("inf"), None, 0
    Xt=torch.tensor(X_tr); yt=torch.tensor(y_tr)
    Xv=torch.tensor(X_va); yv=torch.tensor(y_va)
    for ep in range(epochs):
        model.train()
        opt.zero_grad()
        loss_fn(model(Xt),yt).backward(); opt.step()
        model.eval()
        with torch.no_grad():
            vl = loss_fn(model(Xv),yv).item()
        if vl < best_loss - 1e-5:
            best_loss=vl
            best_state={k:v.clone() for k,v in model.state_dict().items()}
            wait=0
        else:
            wait+=1
            if wait>=patience: break
    model.load_state_dict(best_state)
    return model

lstm_accs, lstm_aucs = [], []
for fold,(tr,va) in enumerate(skf.split(X_sc,y),1):
    m = train_lstm(X_sc[tr].astype(np.float32), y[tr],
                   X_sc[va].astype(np.float32), y[va])
    m.eval()
    with torch.no_grad():
        logits = m(torch.tensor(X_sc[va].astype(np.float32)))
        preds  = logits.argmax(1).numpy()
        probs  = torch.softmax(logits,1)[:,1].numpy()
    acc = accuracy_score(y[va], preds)
    try: auc = roc_auc_score(y[va], probs)
    except: auc = float("nan")
    lstm_accs.append(acc); lstm_aucs.append(auc)
    print(f"  Fold {fold}: acc={acc:.4f}  AUC={auc:.4f}")

print(f"CV Accuracy: {np.mean(lstm_accs):.4f} ± {np.std(lstm_accs):.4f}")

lstm_final = train_lstm(X_sc.astype(np.float32), y,
                        X_sc.astype(np.float32), y, epochs=300, patience=50)
torch.save({"model_state_dict":lstm_final.state_dict()},
           os.path.join(MODEL_DIR,"cnn_lstm_model.pt"))
with open(os.path.join(MODEL_DIR,"cnn_lstm_scaler.pkl"),"wb") as f:
    pickle.dump(scaler, f)
print("✓ CNN+LSTM saved\n")

# ════════════════════════════════════════════════════════
# FINAL SUMMARY
# ════════════════════════════════════════════════════════
print("="*55)
print("ACCURACY SUMMARY")
print("="*55)
print(f"  KNN (LOOCV)     : {knn_acc*100:.2f}%")
print(f"  Naive Bayes (CV): {np.mean(nb_accs)*100:.2f}% ± {np.std(nb_accs)*100:.2f}%")
print(f"  1D CNN (CV)     : {np.mean(cnn_accs)*100:.2f}% ± {np.std(cnn_accs)*100:.2f}%")
print(f"  CNN+LSTM (CV)   : {np.mean(lstm_accs)*100:.2f}% ± {np.std(lstm_accs)*100:.2f}%")
print(f"\nAll models use features: {FEATURES}")
print(f"All models saved to: {MODEL_DIR}")
print("="*55)