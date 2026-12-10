import pandas as pd
from scipy.stats import chi2_contingency

df = pd.read_csv("weapons_clean.csv")
table = pd.crosstab(df["weapon_type"], df["craftable"])
chi2, p, dof, expected = chi2_contingency(table)

print(table)
print("chi-square =", round(chi2, 2), "| p-value =", round(p, 4))
print((expected < 5).sum(), "cells with expected count under 5")
