import pandas as pd
df = pd.read_csv("weapons_with_season.csv")

s28 = df[df.season == 28]
others = set(df[df.season != 28]["name"])
print("season 28 rows:", len(s28), "| names also in other seasons:", s28["name"].isin(others).sum())
print(s28["rarity"].value_counts())
print(s28["name"].head(15).tolist())

print("\ncraftable before season 16:")
print(df[(df.craftable == 1) & (df.season < 16)][["name", "season", "weapon_type"]])

print("\nno season match:")
print(df[df.season.isna()]["rarity"].value_counts())
print(df[df.season.isna()]["name"].head(15).tolist())
