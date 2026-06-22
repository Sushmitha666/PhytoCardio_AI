import os
import json
import pickle
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import classification_report, confusion_matrix

# ── CONFIG ───────────────────────────────────────────────────────────────────
FEATURES_FILE = r"C:\Users\sushm\OneDrive\Desktop\cpi_project\data\features\plant_features_db.json"
OUTPUT_DIR    = r"C:\Users\sushm\OneDrive\Desktop\cpi_project\data\model"
# ─────────────────────────────────────────────────────────────────────────────


def main():
    print("Loading plant features...")
    with open(FEATURES_FILE, "r", encoding="utf-8") as f:
        plant_features = json.load(f)

    # Build X and y
    X, y, plant_names = [], [], []
    for row in plant_features:
        X.append([
            row["sel_cpi_norm"],
            row["sel_area_pct"],
            row["pct_selective"],
            row["fisher_p_value"]
        ])
        y.append(1 if row["label"] == "Cardio" else 0)
        plant_names.append(row["plant"])

    X = np.array(X)
    y = np.array(y)
    print(f"  Plants loaded: {len(X)} ({sum(y)} cardio, {len(y)-sum(y)} non-cardio)")
    print(f"  Features: sel_cpi_norm | sel_area_pct | pct_selective | fisher_p_value")

    # Scale
    scaler   = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # LOOCV
    print("\nRunning LOOCV...")
    knn = KNeighborsClassifier(n_neighbors=3)
    loo = LeaveOneOut()

    y_true, y_pred = [], []
    wrong = []

    for train_idx, test_idx in loo.split(X_scaled):
        X_train, X_test = X_scaled[train_idx], X_scaled[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        knn.fit(X_train, y_train)
        pred = knn.predict(X_test)[0]

        y_true.append(y_test[0])
        y_pred.append(pred)

        if pred != y_test[0]:
            wrong.append({
                "plant":     plant_names[test_idx[0]],
                "true":      "Cardio" if y_test[0] == 1 else "Non-cardio",
                "predicted": "Cardio" if pred == 1 else "Non-cardio"
            })

    accuracy = sum(1 for t, p in zip(y_true, y_pred) if t == p) / len(y_true)

    print(f"\n{'='*55}")
    print(f"  KNN (k=3) + LOOCV Results")
    print(f"{'='*55}")
    print(f"  Accuracy  : {accuracy * 100:.2f}%")
    print(f"  Correct   : {len(y_true) - len(wrong)} / {len(y_true)}")
    print(f"\n  Classification Report:")
    print(classification_report(y_true, y_pred,
                                 target_names=["Non-cardio", "Cardio"]))
    print(f"  Confusion Matrix (rows=true, cols=predicted):")
    print(confusion_matrix(y_true, y_pred))

    if wrong:
        print(f"\n  Misclassified plants ({len(wrong)}):")
        for w in wrong:
            print(f"    {w['plant']} → predicted {w['predicted']} (true: {w['true']})")

    # Train final model on all data
    knn_final = KNeighborsClassifier(n_neighbors=3)
    knn_final.fit(X_scaled, y)

    # Save model
    model_path = os.path.join(OUTPUT_DIR, "knn_model.pkl")
    with open(model_path, "wb") as f:
        pickle.dump({
            "knn":            knn_final,
            "scaler":         scaler,
            "X_train_scaled": X_scaled,
            "y_train":        y,
            "plant_names":    plant_names,
            "feature_names":  ["sel_cpi_norm", "sel_area_pct",
                               "pct_selective", "fisher_p_value"]
        }, f)

    print(f"\n✅ Model saved → {model_path}")
    print(f"   Accuracy: {accuracy * 100:.2f}%")


if __name__ == "__main__":
    main()