import pandas as pd
import matplotlib.pyplot as plt
from sklearn.base import clone
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, ConfusionMatrixDisplay)

df = pd.read_csv("weapons_clean.csv")
stats = ["Stability", "Range", "Impact", "Rounds Per Minute", "Handling", "Reload Speed",
         "Magazine", "Aim Assistance", "Zoom", "Recoil Direction",
         "Airborne Effectiveness", "Ammo Generation"]
cats = ["weapon_type", "element", "ammo", "rarity"]
y = df["craftable"]

models = {
    "Baseline (always not craftable)": (DummyClassifier(strategy="most_frequent"), None),
    "Logistic Regression": (LogisticRegression(max_iter=1000, class_weight="balanced"), None),
    "Decision Tree": (DecisionTreeClassifier(class_weight="balanced", random_state=42),
                      {"model__max_depth": [2, 3, 4, 5, None],
                       "model__min_samples_leaf": [1, 5, 10]}),
}

results, fitted = [], {}
for label, cols in {"all features": stats + cats, "stats only": stats}.items():
    X = df[cols]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)

    num = [c for c in cols if c in stats]
    cat = [c for c in cols if c in cats]
    parts = [("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                               ("sc", StandardScaler())]), num)]
    if cat:
        parts.append(("cat", OneHotEncoder(handle_unknown="ignore"), cat))
    pre = ColumnTransformer(parts)

    for name, (est, grid) in models.items():
        pipe = Pipeline([("pre", clone(pre)), ("model", clone(est))])
        if grid:  # tune on the training data only, preprocessing included in each fold
            pipe = GridSearchCV(pipe, grid, cv=5, scoring="f1")
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        fitted[(label, name)] = pipe
        results.append({
            "features": label, "model": name,
            "accuracy": accuracy_score(y_test, pred),
            "precision": precision_score(y_test, pred, zero_division=0),
            "recall": recall_score(y_test, pred, zero_division=0),
            "f1": f1_score(y_test, pred, zero_division=0)})
        if label == "all features" and not name.startswith("Baseline"):
            ConfusionMatrixDisplay.from_predictions(
                y_test, pred, display_labels=["Not craftable", "Craftable"])
            plt.title(f"Confusion Matrix: {name}")
            plt.tight_layout()
            plt.savefig(f"figures/cm_{name.replace(' ', '_')}.png", dpi=200)
            plt.close()

print("test set size:", len(y_test))
print(pd.DataFrame(results).round(3).to_string(index=False))

lr = fitted[("all features", "Logistic Regression")]
coefs = pd.Series(lr.named_steps["model"].coef_[0],
                  index=lr.named_steps["pre"].get_feature_names_out()).sort_values()
print("\nLowest logistic coefficients:\n", coefs.head(5))
print("\nHighest logistic coefficients:\n", coefs.tail(5))

tree = fitted[("all features", "Decision Tree")]
best = tree.best_estimator_
imp = pd.Series(best.named_steps["model"].feature_importances_,
                index=best.named_steps["pre"].get_feature_names_out()).sort_values(ascending=False)
print("\nBest tree settings:", tree.best_params_)
print(imp.head(8))
