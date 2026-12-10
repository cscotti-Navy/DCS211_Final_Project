import os, json, sqlite3, zipfile, requests, pandas as pd

KEY = {"X-API-Key": os.environ["BUNGIE_API_KEY"]}
base = "https://www.bungie.net"

info = requests.get(base + "/Platform/Destiny2/Manifest/", headers=KEY).json()
path = info["Response"]["mobileWorldContentPaths"]["en"]
open("manifest.zip", "wb").write(requests.get(base + path).content)
with zipfile.ZipFile("manifest.zip") as z:
    db_name = z.namelist()[0]
    z.extractall("manifest")

url = "https://raw.githubusercontent.com/DestinyItemManager/d2-additional-info/master/output/craftable-hashes.json"
craftable = set(requests.get(url).json())

con = sqlite3.connect(f"manifest/{db_name}")
items = [json.loads(j) for (j,) in con.execute("SELECT json FROM DestinyInventoryItemDefinition")]
stat_names = {}
for (j,) in con.execute("SELECT json FROM DestinyStatDefinition"):
    s = json.loads(j)
    stat_names[s["hash"]] = s["displayProperties"]["name"]

rows = []
for it in items:
    if it.get("itemType") != 3:
        continue
    row = {
        "name": it["displayProperties"]["name"],
        "hash": it["hash"],
        "weapon_type": it.get("itemTypeDisplayName"),
        "rarity": it.get("inventory", {}).get("tierTypeName"),
        "ammo": it.get("equippingBlock", {}).get("ammoType"),
        "element": it.get("defaultDamageType"),
        "craftable": int(it["hash"] in craftable),
    }
    for h, s in it.get("stats", {}).get("stats", {}).items():
        row[stat_names.get(int(h), h)] = s["value"]
    rows.append(row)

df = pd.DataFrame(rows)
print(df.shape)
print("craftable matched:", df["craftable"].sum(), "of", len(craftable))
print(df.groupby("craftable").size())
df.to_csv("weapons_raw.csv", index=False)
