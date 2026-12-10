Predicting Craftable Weapons in Destiny 2 Using Machine Learning

DCS 211 Final Course Project, by Louis Scotti

Project overview

Some weapons in Destiny 2 can be crafted by players and others can't. This project asks whether craftable weapons differ from other weapons in their stats or type, and whether a machine learning model can predict which weapons are craftable.

Short answer: in this dataset, they don't differ in any meaningful way. Two t-tests, a chi-square test, a correlation analysis and two classification models all found little to no relationship between a weapon's stats or type and whether it is craftable. See Results.

Data sources
Source	What it provides
Bungie's Destiny 2 manifest (requires a free API key)	Weapon definitions: type, element, ammo type, rarity, base stats and a watermark icon showing the release season
DIM craftable weapon list (repository)	A community list of craftable weapon IDs (219 IDs, November 23, 2026 version)
DIM watermark-to-season file	Maps each watermark icon to a season number

Data was retrieved on December 6, 2026. The manifest is Bungie's data, so it is not included in this repository. The scripts below download it. Processed CSV files are included for convenience.

Setup
Install Python 3 and the packages: pip install pandas numpy matplotlib seaborn scipy scikit-learn requests
Get a free API key: sign in at https://www.bungie.net/en/Application, click Create New App, set Origin Header to *, leave all scopes unchecked, and copy the API Key. You don't need the OAuth client ID or secret.
Store the key as an environment variable. Never put it in a file you commit.
Mac or Linux: export BUNGIE_API_KEY="your-key"
Windows PowerShell: $env:BUNGIE_API_KEY="your-key"
How to run

Run the scripts in this order from the project folder. Each one reads the files made by the one before it.

Step	Script	What it does	Output
1	get_data.py	Downloads the manifest and craftable list, keeps weapons, labels each as craftable (1) or not (0)	weapons_raw.csv
2	add_season.py	Adds each weapon's release season from its watermark icon	weapons_with_season.csv
3	clean_data_v2.py	Applies the cleaning rules below	weapons_clean.csv
4	stats_tests.py	Runs two t-tests (stability and range)	printed output
5	chi_square.py	Runs a chi-square test of weapon type vs. craftable status	printed output
6	make_charts.py	Makes the five charts and prints correlations	figures/
7	model.py	Trains and evaluates the models on an 80:20 split	printed output, confusion matrices in figures/
8	cross_val.py	Repeated cross-validation as a more stable check	printed output

The scripts explore.py, explore2.py and check_season.py were used to inspect the data and decide the cleaning rules.

Data cleaning

Starting from 2,208 raw weapon rows and 36 columns:

Removed the Unnamed: 9 column (every value was 0) and columns that were completely empty after filtering.
Dated each weapon by its watermark icon. 92 weapons couldn't be dated and were dropped. None were craftable.
Kept weapons from seasons 16 to 27, from The Witch Queen (when crafting was introduced) until Bungie stopped adding craftable weapons before the Renegades expansion. Season 28 had 442 weapons and none were craftable, so including it would label weapons as non-craftable that never had the chance to be crafted.
Kept Legendary and Exotic weapons only. No Common, Uncommon or Rare weapons were craftable.
Reduced the data to one row per weapon name, keeping the craftable version when one exists, so reissued versions of the same weapon can't land in both the training and test sets.
Converted element and ammo codes to names.

Final dataset: 634 weapons, 204 craftable (32%).

Some stats only exist for certain weapon types, so many are missing for other types. The two hypothesis tests only use weapons that have the stat. In the models, missing values are filled with the median using the training data only.

Results
Hypothesis tests (significance level 0.05)
Test	Craftable	Not craftable	Result
Welch's t-test, stability	mean 40.9 (n=190)	mean 40.5 (n=415)	t = 0.32, p = 0.748, Cohen's d = 0.03
Welch's t-test, range	mean 47.5 (n=167)	mean 48.2 (n=339)	t = -0.50, p = 0.620, Cohen's d = -0.05
Chi-square, weapon type vs. craftable			chi-square = 14.51, p = 0.561

All three p-values are above 0.05, so none of the null hypotheses are rejected. There is no evidence that average stability or range differs between craftable and non-craftable weapons, or that weapon type is associated with craftability.

Correlations

Every stat's correlation with craftable status is between about -0.07 and 0.05. The strongest is Airborne Effectiveness (-0.07).

Machine learning

Features: weapon type, element, ammo type, rarity and 12 base stats. The target is craftable status. The 80:20 split is stratified, so the test set has 127 weapons. Preprocessing is fit on training data only, and the decision tree is tuned inside the training data. Class weights are balanced.

Single 80:20 split (test set of 127 weapons):

Features	Model	Accuracy	Precision	Recall	F1
All	Baseline (always not craftable)	0.677	0.000	0.000	0.000
All	Logistic Regression	0.496	0.338	0.585	0.429
All	Decision Tree	0.457	0.357	0.854	0.504
Stats only	Logistic Regression	0.504	0.333	0.537	0.411
Stats only	Decision Tree	0.677	0.500	0.634	0.559

Repeated 5-fold cross-validation (5 repeats), mean F1:

Features	Logistic Regression	Decision Tree
All	0.396 (+/- 0.049)	0.427 (+/- 0.088)
Stats only	0.396 (+/- 0.055)	0.428 (+/- 0.095)

The models are no better than each other, and adding weapon type, element, ammo and rarity doesn't help. The one-split score of 0.559 for the stats-only tree was not repeated in cross-validation, so it was most likely a lucky split. Because about 32% of weapons are craftable, simply flagging every weapon as craftable would give an F1 of about 0.49, which is higher than these models' averages.

Confusion matrices are saved in figures/.

Discussion

Craftability appears to be a design and release decision by Bungie, not something tied to a weapon's base stats or type. Together, the tests and models give no evidence that these variables explain it.

Limitations
The analysis finds association, not causation.
The sample is small (634 weapons), and the test set is only 127, so single-split scores are noisy.
Stats are base values and don't capture perks, which may matter more.
The craftable list comes from a community project and may contain errors or gaps.
Weapons are dated by watermark icon, and 92 couldn't be dated. Weapons with several versions are reduced to one row by name.
The 15 craftable weapons first released before season 16 were excluded.
Results apply only to the data versions used.

The model is for educational purposes only.

Files
figures/: charts and confusion matrices
weapons_raw.csv, weapons_with_season.csv, weapons_clean.csv: processed data
.gitignore: excludes the downloaded manifest (manifest/, manifest.zip)
Disclaimer

This is a student project and is not affiliated with or endorsed by Bungie. Destiny 2 is a trademark of Bungie.
