#!/usr/bin/env python3
"""
Rebuild notebooks/02_data_quality_and_eda.ipynb with the current,
corrected data-quality and EDA workflow.

Run from the project root:
    python update_eda_notebook.py

The script does not modify notebook 01 or any source CSV files.
It uses only Python's standard library.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NOTEBOOK_DIR = ROOT / "notebooks"
OUTPUT = NOTEBOOK_DIR / "02_data_quality_and_eda.ipynb"


def md(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.splitlines(keepends=True),
    }


def code(text):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


cells = [
    md("""# Starbucks Promotional Campaign — Data Quality and Exploratory Data Analysis

## 1. Objective

This notebook examines the structure, quality, and observed characteristics of the
Starbucks promotional campaign dataset. The original Training and Test files are
kept separate while their intended roles are assessed.

The analysis focuses on data integrity, treatment and control distributions,
purchase conversion, feature distributions, and observed covariate balance.
"""),
    md("""## 2. Load the Data

The CSV files are expected in `data/raw/`, relative to the project root.
The path logic below supports running the notebook with either the project root
or the `notebooks/` directory as the current working directory.
"""),
    code("""from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

# Locate project root
PROJECT_ROOT = Path.cwd()

if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Load the original files separately
train = pd.read_csv(DATA_DIR / "Training.csv")
test = pd.read_csv(DATA_DIR / "Test.csv")

print(f"Training dataset: {train.shape}")
print(f"Test dataset: {test.shape}")
"""),
    md("""## 3. Data Types and Structure

Inspect the schema, data types, and a sample of observations.
"""),
    code("""print("TRAINING DATASET")
train.info()

print("\\nTEST DATASET")
test.info()

display(train.head())
"""),
    md("""## 4. Data Quality Assessment

Check missing values, duplicated customer IDs, overlap between the two files,
and the valid values of the treatment and outcome variables.
"""),
    code("""# Missing values
missing_values = pd.DataFrame({
    "Training": train.isna().sum(),
    "Test": test.isna().sum()
})
display(missing_values)

# Duplicate IDs within each dataset
print("Duplicate IDs in Training:", train["ID"].duplicated().sum())
print("Duplicate IDs in Test:", test["ID"].duplicated().sum())

# ID overlap between datasets
id_overlap = set(train["ID"]).intersection(set(test["ID"]))
print("IDs shared by Training and Test:", len(id_overlap))

# Check expected values
print("Promotion values:", sorted(train["Promotion"].dropna().unique()))
print("Purchase values:", sorted(train["purchase"].dropna().unique()))

assert set(train["Promotion"].dropna().unique()) <= {"Yes", "No"}
assert set(test["Promotion"].dropna().unique()) <= {"Yes", "No"}
assert set(train["purchase"].dropna().unique()) <= {0, 1}
assert set(test["purchase"].dropna().unique()) <= {0, 1}
"""),
    md("""## 5. Treatment and Control Distribution

Compare the number of customers and purchases in each experimental group.
"""),
    code("""def group_distribution(df, dataset_name):
    result = (
        df.groupby("Promotion")["purchase"]
        .agg(customers="count", purchases="sum")
        .reset_index()
    )
    result.insert(0, "dataset", dataset_name)
    return result

group_counts = pd.concat(
    [
        group_distribution(train, "Training"),
        group_distribution(test, "Test")
    ],
    ignore_index=True
)

display(group_counts)
"""),
    md("""## 6. Purchase Conversion Rate Analysis

The purchase conversion rate is the proportion of customers in each group who
made a purchase. The absolute difference is expressed in percentage points.
"""),
    code("""def conversion_summary(df, dataset_name):
    summary = (
        df.groupby("Promotion")["purchase"]
        .agg(
            customers="count",
            purchases="sum",
            conversion_rate="mean"
        )
        .reset_index()
    )

    summary["conversion_rate"] *= 100
    summary.insert(0, "dataset", dataset_name)
    return summary

conversion_results = pd.concat(
    [
        conversion_summary(train, "Training"),
        conversion_summary(test, "Test")
    ],
    ignore_index=True
)

display(
    conversion_results.style.format({
        "conversion_rate": "{:.3f}%"
    })
)

# Calculate treatment-control differences and relative lift per dataset
conversion_pivot = conversion_results.pivot(
    index="dataset",
    columns="Promotion",
    values="conversion_rate"
)

conversion_effects = pd.DataFrame(index=conversion_pivot.index)
conversion_effects["absolute_difference_pp"] = (
    conversion_pivot["Yes"] - conversion_pivot["No"]
)
conversion_effects["relative_lift_pct"] = (
    (conversion_pivot["Yes"] / conversion_pivot["No"]) - 1
) * 100

display(conversion_effects.round(3))
"""),
    md("""## 7. Training vs. Test Feature Comparison

Compare descriptive statistics for the available features across the two files.
This is a descriptive comparison of the files, not evidence by itself about how
the split was created.
"""),
    code("""features = [f"V{i}" for i in range(1, 8)]

train_stats = train[features].describe().T[
    ["mean", "std", "min", "max"]
].add_prefix("train_")

test_stats = test[features].describe().T[
    ["mean", "std", "min", "max"]
].add_prefix("test_")

feature_comparison = train_stats.join(test_stats)
display(feature_comparison.round(4))
"""),
    md("""## 8. Treatment-Control Balance Assessment

### 8.1 Continuous features: Standardized Mean Difference

V2 and V3 are treated as continuous for this descriptive balance diagnostic.
The standardized mean difference (SMD) is calculated using the pooled standard
deviation. Absolute SMD values below 0.10 are often used as a practical
descriptive reference, not as a formal test of randomization.
"""),
    code("""continuous_features = ["V2", "V3"]

def calculate_smd_continuous(df, columns):
    control = df.loc[df["Promotion"] == "No"]
    treatment = df.loc[df["Promotion"] == "Yes"]

    rows = []

    for feature in columns:
        mean_control = control[feature].mean()
        mean_treatment = treatment[feature].mean()

        std_control = control[feature].std()
        std_treatment = treatment[feature].std()

        pooled_std = np.sqrt(
            (std_control**2 + std_treatment**2) / 2
        )

        smd = (
            (mean_treatment - mean_control) / pooled_std
            if pooled_std != 0 else np.nan
        )

        rows.append({
            "feature": feature,
            "SMD": smd,
            "absolute_SMD": abs(smd)
        })

    return pd.DataFrame(rows)

smd_training = calculate_smd_continuous(train, continuous_features)
smd_test = calculate_smd_continuous(test, continuous_features)

smd_comparison = smd_training[["feature", "SMD"]].merge(
    smd_test[["feature", "SMD"]],
    on="feature",
    suffixes=("_training", "_test")
)

display(smd_comparison.round(4))
"""),
    md("""### 8.2 Categorical features: category proportions and chi-square test

V1, V4, V5, V6, and V7 are treated as categorical based on their limited
integer-valued support. For each feature, compare category proportions between
Treatment and Control and calculate a chi-square test of independence.

With large samples, small differences can produce small p-values. Interpret
these tests alongside the category proportions and effect sizes; do not use
p-values alone to judge practical balance.
"""),
    code("""categorical_features = ["V1", "V4", "V5", "V6", "V7"]

def categorical_balance(df, dataset_name):
    test_rows = []
    proportion_tables = {}

    for feature in categorical_features:
        counts = pd.crosstab(df[feature], df["Promotion"])
        proportions = pd.crosstab(
            df[feature],
            df["Promotion"],
            normalize="columns"
        )

        # Ensure both group columns are present and consistently ordered
        counts = counts.reindex(columns=["No", "Yes"], fill_value=0)
        proportions = proportions.reindex(
            columns=["No", "Yes"], fill_value=0
        )

        chi2, p_value, dof, expected = chi2_contingency(counts)

        test_rows.append({
            "dataset": dataset_name,
            "feature": feature,
            "chi2": chi2,
            "p_value": p_value,
            "degrees_of_freedom": dof
        })

        proportion_tables[(dataset_name, feature)] = proportions

    return pd.DataFrame(test_rows), proportion_tables

cat_train_results, cat_train_props = categorical_balance(train, "Training")
cat_test_results, cat_test_props = categorical_balance(test, "Test")

categorical_balance_results = pd.concat(
    [cat_train_results, cat_test_results],
    ignore_index=True
)

display(
    categorical_balance_results.style.format({
        "chi2": "{:.3f}",
        "p_value": "{:.6g}"
    })
)

# Display treatment/control category proportions for each feature
for key, proportions in {**cat_train_props, **cat_test_props}.items():
    print(f"\\n{key[0]} — {key[1]} category proportions")
    display(proportions.round(4))
"""),
    md("""## 9. Feature Profiling

Inspect the number of unique values, missing values, and ranges. The available
files do not document the business meaning of V1–V7, so no semantic labels are
assigned to these features.
"""),
    code("""feature_profile = pd.DataFrame({
    "dtype": train[features].dtypes.astype(str),
    "unique_values": train[features].nunique(),
    "missing_values": train[features].isna().sum(),
    "min": train[features].min(),
    "max": train[features].max()
})

display(feature_profile)
"""),
    code("""# Inspect the observed values of discrete or potentially categorical features
for col in ["V1", "V4", "V5", "V6", "V7"]:
    print(f"\\n{col} — Value counts")
    display(
        train[col]
        .value_counts(dropna=False)
        .sort_index()
        .to_frame("count")
    )

# Inspect V3's distinct values and frequency pattern
print("\\nV3 — Number of distinct values:", train["V3"].nunique())
display(train["V3"].describe().to_frame("V3"))
"""),
    md("""## 10. Key Findings

Complete this section after running all cells. Report only values produced by the
notebook.

The initial inspection previously indicated:
- Training contains 84,534 observations and Test contains 41,650.
- No missing values, duplicate IDs within either file, or overlapping IDs were
  found in the inspected data.
- Both files contain Treatment (`Promotion = Yes`) and Control (`Promotion = No`)
  observations.
- The treatment group showed a higher observed purchase conversion rate than
  the control group in both files.
- Continuous and categorical balance diagnostics are reported separately above.

These descriptive findings do not establish how the files were split or prove
that treatment assignment was randomized. The intended role of Training and
Test, and the experiment's assignment mechanism, must be supported by source
documentation before finalizing the inferential and predictive evaluation plan.

The Training and Test files remain separate in this notebook.
"""),
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python (starbucks-ab)",
            "language": "python",
            "name": "starbucks-ab"
        },
        "language_info": {
            "name": "python",
            "version": "3.11"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}


def main():
    NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8") as f:
        json.dump(notebook, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Updated notebook created: {OUTPUT}")
    print(f"Total cells: {len(cells)}")
    print("Notebook 01 and all CSV files were left unchanged.")
    print("Open notebook 02 and use Run All to execute the workflow.")


if __name__ == "__main__":
    main()
