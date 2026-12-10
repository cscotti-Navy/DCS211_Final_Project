import json, glob, sqlite3, pandas as pd

df = pd.read_csv("weapons_with_season.csv").drop(columns=["Unnamed: 9"])

# release season = earliest season any version of the name appears
dated = df[df["season"].notna()].copy()
dated["first_season"] = dated.groupby("name")["season"].transform("min")

keep = dated[
    dated["first_season"].between(16, 27)
    & (dated["season"] <= 27)
    & dated["rarity"].isin(["Legendary", "Exotic"])
]

# one row per name: craftable version first, otherwise the earliest season
clean = (keep.sort_values(["craftable", "season"], ascending=[False, True])
             .drop_duplicates("name"))

clean = clean.dropna(axis=1, how="all")

clean["element"] = clean["element"].map(
    {1: "Kinetic", 2: "Arc", 3: "Solar", 4: "Void", 6: "Stasis", 7: "Strand"})
clean["ammo"] = clean["ammo"].map({1: "Primary", 2: "Special", 3: "Heavy"})

# check element names against the manifest
con = sqlite3.connect(glob.glob("manifest/*")[0])
for (j,) in con.execute("SELECT json FROM DestinyDamageTypeDefinition"):
    d = json.loads(j)
    print(d.get("enumValue"), d["displayProperties"]["name"])

print(clean.shape)
print(clean["craftable"].value_counts())
print(clean["craftable"].mean().round(3), "craftable share")
print(clean.isna().sum().sort_values(ascending=False).head(12))
print(clean.groupby("weapon_type")["craftable"].agg(["count", "sum"]))
clean.to_csv("weapons_clean.csv", index=False)
