import json, glob, sqlite3, requests, pandas as pd
df = pd.read_csv("weapons_raw.csv")

con = sqlite3.connect(glob.glob("manifest/*")[0])
wm = {}
for (j,) in con.execute("SELECT json FROM DestinyInventoryItemDefinition"):
    it = json.loads(j)
    if it.get("itemType") == 3:
        wm[it["hash"]] = it.get("iconWatermark")
df["watermark"] = df["hash"].map(wm)

url = "https://raw.githubusercontent.com/DestinyItemManager/d2-additional-info/master/output/watermark-to-season.json"
df["season"] = df["watermark"].map(requests.get(url).json())

print("no watermark:", df["watermark"].isna().sum(), "| no season match:", df["season"].isna().sum())
print(pd.crosstab(df["season"].fillna(-1), df["craftable"]))
df.to_csv("weapons_with_season.csv", index=False)
