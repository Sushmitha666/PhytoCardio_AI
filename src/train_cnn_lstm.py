import json, os, pickle
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import accuracy_score, roc_auc_score

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT_FILE = os.path.join(BASE,"data","features","plant_features_db.json")
MODEL_DIR = os.path.join(BASE,"data","model")

# ======================
# CNN + LSTM MODEL
# ======================
class CNNLSTM(nn.Module):
    def __init__(self,n_features=3):
        super().__init__()

        self.conv = nn.Conv1d(1,16,kernel_size=2)
        self.relu = nn.ReLU()

        self.lstm = nn.LSTM(
            input_size=16,
            hidden_size=32,
            batch_first=True
        )

        self.fc = nn.Linear(32,2)

    def forward(self,x):
        x = x.unsqueeze(1)     # (B,1,3)
        x = self.relu(self.conv(x))   # (B,16,2)
        x = x.permute(0,2,1)          # (B,2,16)

        out,_ = self.lstm(x)
        x = out[:,-1,:]

        return self.fc(x)

# ======================
# Load data
# ======================
with open(FEAT_FILE) as f:
    data = json.load(f)

X=[]
y=[]

for d in data:
    X.append([
        d["sel_cpi_norm"],
        d["sel_area_pct"],
        d["pct_selective"]
    ])
    y.append(1 if d["label"]=="Cardio" else 0)

X=np.array(X,dtype=np.float32)
y=np.array(y)

scaler=StandardScaler()
X=scaler.fit_transform(X)

# ======================
# CV
# ======================
kf=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)

accs=[]
aucs=[]

for fold,(tr,va) in enumerate(kf.split(X,y),1):

    model=CNNLSTM()
    opt=optim.Adam(model.parameters(),lr=0.001)
    loss_fn=nn.CrossEntropyLoss()

    X_tr=torch.tensor(X[tr])
    y_tr=torch.tensor(y[tr])

    for epoch in range(200):
        opt.zero_grad()
        out=model(X_tr)
        loss=loss_fn(out,y_tr)
        loss.backward()
        opt.step()

    model.eval()
    with torch.no_grad():
        logits=model(torch.tensor(X[va]))
        pred=logits.argmax(1).numpy()
        prob=torch.softmax(logits,1)[:,1].numpy()

    acc=accuracy_score(y[va],pred)
    auc=roc_auc_score(y[va],prob)

    accs.append(acc)
    aucs.append(auc)

    print(f"Fold {fold}: acc={acc:.4f} auc={auc:.4f}")

print("\nCV ACC:",np.mean(accs))

# ======================
# train final
# ======================
model=CNNLSTM()
opt=optim.Adam(model.parameters(),lr=0.001)
loss_fn=nn.CrossEntropyLoss()

X_t=torch.tensor(X)
y_t=torch.tensor(y)

for epoch in range(200):
    opt.zero_grad()
    out=model(X_t)
    loss=loss_fn(out,y_t)
    loss.backward()
    opt.step()

os.makedirs(MODEL_DIR,exist_ok=True)

torch.save(
    {"model_state_dict":model.state_dict()},
    os.path.join(MODEL_DIR,"cnn_lstm_model.pt")
)

with open(
    os.path.join(MODEL_DIR,"cnn_lstm_scaler.pkl"),
    "wb"
) as f:
    pickle.dump(scaler,f)

print("Saved CNN+LSTM model")