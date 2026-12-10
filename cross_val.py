import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import RepeatedStratifiedKFold, GridSearchCV, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

df = pd.read_csv("weapons_clean.csv")
stats = ["Stability", "Range", "Impact", "Rounds Per Minute", "Handling", "Reload Speed",
         "Magazine", "Aim Assistance", "Zoom", "Recoil Direction",
         "Airborne Effectiveness", "Ammo Generation"]
cats = ["weapon_type", "element", "ammo", "rarity"]
y = df["craftable"]

models = {
    "Logistic Regression": (LogisticRegression(max_iter=1000, class_weight="balanced"), None),
    "Decision Tree": (DecisionTreeClassifier(class_weight="balanced", random_state=42),
                      {"model__max_depth": [2, 3, 4, 5, None],
                       "model__min_samples_leaf": [1, 5, 10]}),
}
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=42)

for label, cols in {"all features": stats + cats, "stats only": stats}.items():
    X = df[cols]
    num = [c for c in cols if c in stats]
    cat = [c for c in cols if c in cats]
    parts = [("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                               ("sc", StandardScaler())]), num)]
    if cat:
        parts.append(("cat", OneHotEncoder(handle_unknown="ignore"), cat))
    pre = ColumnTransformer(parts)
    for name, (est, grid) in models.items():
        pipe = Pipeline([("pre", clone(pre)), ("model", clone(est))])
        if grid:
            pipe = GridSearchCV(pipe, grid, cv=3, scoring="f1")
        scores = cross_val_score(pipe, X, y, cv=cv, scoring="f1")
        print(f"{label:13s} {name:20s} mean F1 = {scores.mean():.3f} (+/- {scores.std():.3f})")
