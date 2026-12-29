"""Rebuild web/model.json from the dataset (desktop app settings, duplicate rows removed)."""
import json, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

df = pd.read_csv("BlockchainMedicalFL/Dataset/diabetes.csv").drop_duplicates()
X, y = df.drop(columns="Outcome"), df.Outcome
Xa, Xb, ya, yb = train_test_split(X.values, y, test_size=0.2, random_state=42)
m = RandomForestClassifier(n_estimators=100, random_state=42).fit(Xa, ya)

def node(t, i):
    if t.children_left[i] < 0:
        v = t.value[i][0]
        return round(float(v[1] / v.sum()), 4)
    return [int(t.feature[i]), round(float(t.threshold[i]), 4),
            node(t, t.children_left[i]), node(t, t.children_right[i])]

acc = round(float((m.predict(Xb) == yb).mean()), 4)
json.dump({"features": list(X.columns), "accuracy": acc, "test_size": len(yb),
           "trees": [node(e.tree_, 0) for e in m.estimators_]},
          open("web/model.json", "w"), separators=(",", ":"))
print("accuracy", acc, "majority baseline", round(float(1 - yb.mean()), 4), "rows", len(df))
print((X == 0).sum().to_dict())
print("check", X.iloc[0].tolist(), m.predict_proba(X.values[:1])[0][1])

# copy the model into the page
h = open("web/index.html", encoding="utf-8").read()
a, b = h.index("/*MODEL*/") + 9, h.index("/*END*/")
open("web/index.html", "w", encoding="utf-8").write(h[:a] + open("web/model.json").read() + h[b:])
