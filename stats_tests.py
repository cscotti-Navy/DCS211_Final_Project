import numpy as np, pandas as pd
from scipy.stats import ttest_ind

df = pd.read_csv("weapons_clean.csv")
print(df[["Attack", "Power"]].describe())
print(df.groupby("craftable")[["Attack", "Power"]].mean())

def run(col):
    a = df.loc[df.craftable == 1, col].dropna()
    b = df.loc[df.craftable == 0, col].dropna()
    t = ttest_ind(a, b, equal_var=False)
    sp = np.sqrt(((len(a)-1)*a.var() + (len(b)-1)*b.var()) / (len(a)+len(b)-2))
    d = (a.mean() - b.mean()) / sp
    print(f"\n{col}: craftable n={len(a)} mean={a.mean():.1f} | other n={len(b)} mean={b.mean():.1f}")
    print(f"t={t.statistic:.2f}  p={t.pvalue:.4f}  Cohen's d={d:.2f}")

run("Stability")
run("Range")
