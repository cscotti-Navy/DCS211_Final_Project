import pandas as pd

df = pd.read_csv("weapons_with_season.csv").drop(columns=["Unnamed: 9"])
dated = df[df["season"].notna()].copy()
dated["first_season"] = dated.groupby("name")["season"].transform("min")

def build(strict):
    mask = dated["season"].between(16, 27) & dated["rarity"].isin(["Legendary", "Exotic"])
    if strict:
        mask &= dated["first_season"].between(16, 27)
    out = (dated[mask]
           .sort_values(["craftable", "season"], ascending=[False, True])
           .drop_duplicates("name")
           .dropna(axis=1, how="all"))
    out["element"] = out["element"].map(
        {1: "Kinetic", 2: "Arc", 3: "Solar", 4: "Void", 6: "Stasis", 7: "Strand"})
    out["ammo"] = out["ammo"].map({1: "Primary", 2: "Special", 3: "Heavy"})
    return out

strict, loose = build(True), build(False)
for label, d in [("strict", strict), ("loose", loose)]:
    print(label, d.shape, d["craftable"].value_counts().to_dict(),
          round(d["craftable"].mean(), 3))

print(loose.isna().mean().round(2).sort_values())
print(loose.groupby("weapon_type")["craftable"].agg(["count", "sum"]))

strict.to_csv("weapons_clean_strict.csv", index=False)
loose.to_csv("weapons_clean.csv", index=False)
