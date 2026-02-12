# %%
# ============================================================
# RANDOM FOREST – FULLY TRANSPARENT TRAINING & VISUAL ANALYSIS
# ============================================================

# pip install pandas numpy scikit-learn matplotlib seaborn joblib

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

# %%
# ============================================================
# STEP 1: Load Dataset
# ============================================================
df = pd.read_csv(
    r"dataset/final_crop_dataset.csv"
)

print("DATASET LOADED SUCCESSFULLY")
print("Shape:", df.shape)
print(df.head())
## ============================================================
# HARDWARE-ALIGNED FEATURE SELECTION
# Sensors used: DHT11 + Raindrop Sensor
# ============================================================

TARGET = "label"

FEATURES = [
    "temperature",
    "humidity",
    "rainfall"
]

X = df[FEATURES].fillna(df[FEATURES].median())
y = df[TARGET]

print("✅ Model trained using hardware sensor features:")
print(FEATURES)

# %%
# ============================================================
# STEP 2: Encode Labels
# ============================================================
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

print("\nLABEL ENCODING MAP:")
for i, cls in enumerate(label_encoder.classes_):
    print(i, "→", cls)

# %%
# ============================================================
# STEP 3: Train-Test Split
# ============================================================
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded,
    test_size=0.2,
    random_state=42,
    stratify=y_encoded
)

print("\nTrain size:", X_train.shape)
print("Test size :", X_test.shape)

# %%
# ============================================================
# STEP 4: Accuracy vs Number of Trees (CLEAR OUTPUT)
# ============================================================
tree_range = [10, 50, 100, 200, 300]
train_acc = []
test_acc = []
oob_scores = []

print("\nTRAINING RANDOM FOREST WITH DIFFERENT TREE COUNTS\n")

for n in tree_range:
    rf = RandomForestClassifier(
        n_estimators=n,
        random_state=42,
        oob_score=True,
        n_jobs=-1
    )
    rf.fit(X_train, y_train)

    tr_acc = accuracy_score(y_train, rf.predict(X_train))
    te_acc = accuracy_score(y_test, rf.predict(X_test))
    oob = rf.oob_score_

    train_acc.append(tr_acc)
    test_acc.append(te_acc)
    oob_scores.append(oob)

    print(f"Trees: {n:3d} | Train Acc: {tr_acc:.4f} | "
          f"Val Acc: {te_acc:.4f} | OOB Acc: {oob:.4f}")

# Plot accuracy improvement
plt.figure(figsize=(9,5))
plt.plot(tree_range, train_acc, marker='o', label="Training Accuracy")
plt.plot(tree_range, test_acc, marker='o', label="Validation Accuracy")
plt.plot(tree_range, oob_scores, marker='o', label="OOB Accuracy")
plt.xlabel("Number of Trees")
plt.ylabel("Accuracy")
plt.title("Random Forest Accuracy Improvement Curve")
plt.legend()
plt.grid(True)
plt.show()

# %%
# ============================================================
# STEP 5: Train FINAL Optimized Model
# ============================================================
print("\nTRAINING FINAL RANDOM FOREST MODEL (300 TREES)")

final_model = RandomForestClassifier(
    n_estimators=300,
    max_depth=15,
    random_state=42,
    n_jobs=-1
)

final_model.fit(X_train, y_train)

y_pred = final_model.predict(X_test)

final_accuracy = accuracy_score(y_test, y_pred)

print("\nFINAL MODEL ACCURACY:", round(final_accuracy * 100, 2), "%")

# %%

# ============================================================
# STEP 6: Classification Report
# ============================================================
print("\nCLASSIFICATION REPORT:")
print(classification_report(
    y_test, y_pred,
    target_names=label_encoder.classes_
))

# %%
# ============================================================
# STEP 7: Confusion Matrix
# ============================================================
cm = confusion_matrix(y_test, y_pred)

plt.figure(figsize=(8,6))
sns.heatmap(cm, cmap="Blues")
plt.title("Confusion Matrix")
plt.xlabel("Predicted Class")
plt.ylabel("Actual Class")
plt.show()

# %%
# ============================================================
# STEP 8: Feature Importance
# ============================================================
importances = final_model.feature_importances_
indices = np.argsort(importances)[::-1]

plt.figure(figsize=(9,5))
plt.bar(range(len(FEATURES)), importances[indices])
plt.xticks(range(len(FEATURES)),
           [FEATURES[i] for i in indices],
           rotation=45)
plt.title("Feature Importance (Random Forest)")
plt.ylabel("Importance Score")
plt.show()

# %%
# ============================================================
# STEP 9: Box Plot (Data Distribution)
# ============================================================
plt.figure(figsize=(11,5))
sns.boxplot(data=X)
plt.xticks(rotation=45)
plt.title("Feature Distribution (Box Plot)")
plt.show()

# %%
# ============================================================
# STEP 10: Save Model Artifacts
# ============================================================
import joblib
import os

os.makedirs("model", exist_ok=True)

joblib.dump(final_model, "model/crop_model.pkl")
joblib.dump(label_encoder, "model/label_encoder.pkl")

print("Model and label encoder saved successfully ✅")


# %%
# ============================================================
# STEP 11: SAVE ALL RESULTS TO TEXT FILE (TRANSPARENT LOG)
# ============================================================

os.makedirs("logs", exist_ok=True)
results_txt_path = "logs/training_results.txt"

with open(results_txt_path, "w") as f:
    f.write("EPICS – Random Forest Training Results\n")
    f.write("=" * 50 + "\n\n")

    f.write("DATASET INFORMATION\n")
    f.write(f"Total samples: {df.shape[0]}\n")
    f.write(f"Total features: {len(FEATURES)}\n\n")

    f.write("FEATURES USED:\n")
    for feat in FEATURES:
        f.write(f"- {feat}\n")

    f.write("\nLABEL ENCODING:\n")
    for i, cls in enumerate(label_encoder.classes_):
        f.write(f"{i} -> {cls}\n")

    f.write("\nACCURACY vs NUMBER OF TREES:\n")
    for i in range(len(tree_range)):
        f.write(
            f"Trees: {tree_range[i]} | "
            f"Train Acc: {train_acc[i]:.4f} | "
            f"Val Acc: {test_acc[i]:.4f} | "
            f"OOB Acc: {oob_scores[i]:.4f}\n"
        )

    f.write("\nFINAL MODEL PERFORMANCE:\n")
    f.write(f"Final Accuracy: {final_accuracy * 100:.2f}%\n\n")

    f.write("CLASSIFICATION REPORT:\n")
    f.write(
        classification_report(
            y_test, y_pred,
            target_names=label_encoder.classes_
        )
    )

print("✔ Training results saved to logs/training_results.txt")


# %%
# ============================================================
# STEP 12: SAVE MODEL FILES (LOCAL PROJECT PATH)
# ============================================================

os.makedirs("model", exist_ok=True)

model_path = "model/crop_model.pkl"
encoder_path = "model/label_encoder.pkl"

joblib.dump(final_model, model_path)
joblib.dump(label_encoder, encoder_path)

print("✔ crop_model.pkl saved in model/")
print("✔ label_encoder.pkl saved in model/")

# %%
print("✔ Model and logs are saved locally")
print("✔ model/crop_model.pkl")
print("✔ model/label_encoder.pkl")
print("✔ logs/training_results.txt")

# %%



