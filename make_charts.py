import os
import pandas as pd, matplotlib.pyplot as plt, seaborn as sns

os.makedirs("figures", exist_ok=True)
df = pd.read_csv("weapons_clean.csv")
df["Status"] = df["craftable"].map({0: "Not craftable", 1: "Craftable"})
order = ["Not craftable", "Craftable"]
stats = ["Stability", "Range", "Impact", "Rounds Per Minute", "Handling", "Reload Speed",
         "Magazine", "Aim Assistance", "Zoom", "Recoil Direction", "Airborne Effectiveness"]

# 1. Craftable vs non-craftable counts
plt.figure(figsize=(5, 4))
sns.countplot(data=df, x="Status", order=order)
plt.title("Craftable vs. Non-Craftable Weapons (Seasons 16-27)")
plt.xlabel("Weapon status"); plt.ylabel("Number of weapons")
plt.tight_layout(); plt.savefig("figures/01_craftable_counts.png", dpi=200); plt.close()

# 2. Craftable share by weapon type
share = (df.groupby("weapon_type")["craftable"].mean() * 100).sort_values()
plt.figure(figsize=(7, 5))
share.plot(kind="barh")
plt.title("Share of Weapons That Are Craftable, by Weapon Type")
plt.xlabel("Craftable weapons (%)"); plt.ylabel("Weapon type")
plt.tight_layout(); plt.savefig("figures/02_share_by_type.png", dpi=200); plt.close()

# 3. Box plots of key stats
fig, axes = plt.subplots(2, 2, figsize=(9, 7))
for ax, col in zip(axes.flat, ["Stability", "Range", "Impact", "Handling"]):
    sns.boxplot(data=df, x="Status", y=col, order=order, ax=ax)
    ax.set_title(f"{col} by Craftable Status")
    ax.set_xlabel("Weapon status"); ax.set_ylabel(col)
plt.tight_layout(); plt.savefig("figures/03_boxplots.png", dpi=200); plt.close()

# 4. Scatter: Stability vs Range
plt.figure(figsize=(6, 5))
sns.scatterplot(data=df, x="Stability", y="Range", hue="Status", hue_order=order, alpha=0.6)
plt.title("Stability vs. Range, by Craftable Status")
plt.xlabel("Stability"); plt.ylabel("Range")
plt.tight_layout(); plt.savefig("figures/04_scatter.png", dpi=200); plt.close()

# 5. Correlation heatmap
corr = df[stats + ["craftable"]].corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, annot_kws={"size": 7})
plt.title("Correlation of Weapon Stats and Craftable Status")
plt.tight_layout(); plt.savefig("figures/05_heatmap.png", dpi=200); plt.close()

print(corr["craftable"].drop("craftable").sort_values())
