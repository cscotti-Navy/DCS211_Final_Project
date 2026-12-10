import json, glob, sqlite3, pandas as pd
df = pd.read_csv("weapons_raw.csv")

print(df["Unnamed: 9"].describe())
print(pd.crosstab(df["rarity"], df["craftable"]))
print(df["element"].value_counts())
print(df["ammo"].value_counts())

g = df.groupby("name")["craftable"].agg(["count", "max"])
print("versions per name, for names with a craftable version:")
print(g[g["max"] == 1]["count"].value_counts())

con = sqlite3.connect(glob.glob("manifest/*")[0])
h = int(df[df.craftable == 1].iloc[0]["hash"])
for (j,) in con.execute("SELECT json FROM DestinyInventoryItemDefinition"):
    it = json.loads(j)
    if it["hash"] == h:
        print(it["displayProperties"]["name"])
        print(sorted(it.keys()))
        for k in ["iconWatermark", "seasonHash", "collectibleHash", "quality"]:
            print(k, it.get(k))
        break
