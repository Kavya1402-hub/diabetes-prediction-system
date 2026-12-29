"""Run from the project root: python -m ml.train"""
import json
import joblib, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn import metrics as m
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from ml.predict import MODEL

df = pd.read_csv("data/diabetes.csv").drop_duplicates()
print(df.describe().round(2), df.Outcome.value_counts(), sep="\n")          # exploration
X, y = df.drop(columns="Outcome").copy(), df.Outcome
cols = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
X[cols] = X[cols].replace(0, np.nan)                                       # 0 means missing
print(X.isna().sum())
Xa, Xb, ya, yb = train_test_split(X.values, y, test_size=0.2, stratify=y, random_state=42)
models = {
    "logistic": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000)),
    "forest": make_pipeline(SimpleImputer(strategy="median"), RandomForestClassifier(300, min_samples_leaf=5, random_state=42))}
# choose by cross-validation on training data only; all 8 features are kept
best = max(models, key=lambda k: cross_val_score(models[k], Xa, ya, cv=5, scoring="roc_auc").mean())
model = models[best].fit(Xa, ya)
pred, prob = model.predict(Xb), model.predict_proba(Xb)[:, 1]
report = {"model": best, "test_rows": len(yb),
          **{n: round(float(f(yb, pred)), 3) for n, f in [("accuracy", m.accuracy_score),
             ("precision", m.precision_score), ("recall", m.recall_score), ("f1", m.f1_score)]},
          "roc_auc": round(float(m.roc_auc_score(yb, prob)), 3),
          "confusion_matrix": m.confusion_matrix(yb, pred).tolist()}
joblib.dump(model, MODEL)
MODEL.with_name("metrics.json").write_text(json.dumps(report, indent=2))
print(report)
