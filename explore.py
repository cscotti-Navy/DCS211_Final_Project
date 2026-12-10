import pandas as pd
df = pd.read_csv("weapons_raw.csv")
print(df.columns.tolist())
print(df.head())
print(df.isna().sum().sort_values(ascending=False).head(15))
print(df["name"].duplicated().sum(), "duplicate names")
print(df.groupby("weapon_type")["craftable"].agg(["count", "sum"]))
print(df["rarity"].value_counts())
