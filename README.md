# Starbucks Promotional Campaign: A/B Testing, Uplift Modeling & Campaign Economics

An end-to-end business analytics project exploring how promotional
campaign data can support better targeting decisions. The project
combines exploratory data analysis, statistical A/B testing,
customer-level uplift modeling, and campaign economics to assess whether
a promotion is associated with higher purchase rates and how a campaign
could be targeted more efficiently.

> **Important interpretation note:** The available project documentation
> does not describe the treatment-assignment mechanism or establish that
> the data came from a randomized controlled experiment. Results are
> therefore presented as observed treatment--control differences and
> model-based targeting estimates---not as definitive causal effects.

## Project Overview

Promotional campaigns create a practical allocation problem: sending an
offer to every customer may be wasteful, while targeting customers who
are more likely to respond *because of* the promotion may improve
campaign efficiency.

This project investigates that problem using the Starbucks Promotional
Campaign dataset. It follows an analytical workflow from data validation
through statistical comparison and uplift modeling, ending with an
illustrative economic assessment of alternative targeting policies.

### Business question

**How can customer-level response estimates help prioritize promotional
offers, and what is the potential economic impact of different campaign
targeting strategies?**

The analysis is organized around four complementary questions:

1.  Are purchase rates different between customers recorded as receiving
    the promotion and those recorded as not receiving it?
2.  How well can purchase probabilities be estimated separately for the
    two groups?
3.  What does the difference between those probabilities suggest about
    customer-level uplift and ranking stability?
4.  How do alternative targeting policies compare under explicit
    campaign-cost and contribution-margin assumptions?

## Dataset

The dataset is available in the [`jroessler/autoum` repository, `intmar`
branch](https://github.com/jroessler/autoum/tree/intmar). The original
project description refers to a Starbucks take-home assignment and
describes a promotion associated with a **\$10 product price** and a
**\$0.15 promotion delivery cost**.

The project uses two files:

  ------------------------------------------------------------------------
  File                                  Observations Role in this analysis
  --------------------- ---------------------------- ---------------------
  `Training.csv`                              84,534 Model development and
                                                     out-of-fold analysis

  `Test.csv`                                  41,650 Held-out evaluation
                                                     and campaign-policy
                                                     analysis

  **Combined**                           **126,184** Overall dataset size
  ------------------------------------------------------------------------

The files contain 10 columns:

-   `ID`: customer identifier
-   `Promotion`: promotion group (`Yes` / `No`)
-   `purchase`: binary purchase outcome (`1` / `0`)
-   `V1`--`V7`: customer attributes

No missing values, duplicate IDs, or customer-ID overlap between the two
files were found during the data-quality checks. `V1`, `V4`, `V5`, `V6`,
and `V7` are treated as categorical variables; `V2` and `V3` are treated
as continuous variables.

### Data interpretation and limitations

The original documentation identifies the files as training and test
data, but does not explain how the split was created or how promotion
assignment was performed. The analysis therefore:

-   keeps Training and Test results separate;
-   checks observed covariate balance but does not treat balance as
    proof of randomization;
-   avoids interpreting treatment--control differences or individual
    uplift predictions as established causal effects.

## Analytical Workflow

The project is implemented as a sequence of Jupyter notebooks.

  -----------------------------------------------------------------------------------------------------
  Notebook                                              Focus                   Main activities
  ----------------------------------------------------- ----------------------- -----------------------
  `01_business_understanding.ipynb`                     Business understanding  Defines the business
                                                                                problem, analytical
                                                                                questions, metrics,
                                                                                hypotheses, scope, and
                                                                                limitations

  `02_data_quality_and_eda.ipynb`                       Data quality and EDA    Validates files, checks
                                                                                missing values and IDs,
                                                                                examines group sizes,
                                                                                conversion rates, and
                                                                                observed covariate
                                                                                balance

  `03_ab_testing_analysis_final.ipynb`                  A/B testing             Compares purchase
                                                                                proportions, calculates
                                                                                confidence intervals,
                                                                                performs a two-sided
                                                                                two-proportion z-test,
                                                                                and interprets the
                                                                                results

  `04_uplift_modeling_calibration_stability_v3.ipynb`   Uplift modeling         Compares response
                                                                                models, generates
                                                                                out-of-fold
                                                                                predictions, assesses
                                                                                calibration and ranking
                                                                                stability, and produces
                                                                                test-set uplift scores

  `05_business_impact_campaign_economics.ipynb`         Business impact         Compares targeting
                                                                                policies and estimates
                                                                                campaign economics
                                                                                under explicit
                                                                                assumptions
  -----------------------------------------------------------------------------------------------------

### Statistical A/B testing

The primary outcome is the binary `purchase` variable. The analysis
compares the observed purchase proportions for the Promotion and Control
groups.

-   **Null hypothesis:** the two observed purchase proportions are
    equal.
-   **Alternative hypothesis:** the two observed purchase proportions
    are different.
-   **Significance level:** 5%.
-   **Inference:** two-sided two-proportion z-test and a 95% confidence
    interval for the difference in proportions.

The estimated difference is reported in percentage points, alongside
relative lift. These are observed group differences; causal
interpretation depends on an assignment mechanism that is not documented
in the available source.

### Uplift modeling

The modeling workflow estimates purchase probability separately for
customers in the Promotion and Control groups. The difference between
the two predicted probabilities is used as a model-based uplift score:

`uplift = predicted_purchase_treatment - predicted_purchase_control`

The model comparison considers Logistic Regression and Random Forest
alternatives. Model selection uses validation log loss, while additional
diagnostics assess probability calibration and the stability of customer
rankings across repeated subsamples.

The selected hybrid configuration uses:

-   **Promotion group:** conservative Random Forest
-   **Control group:** Logistic Regression

The resulting test-set predictions are exported to
`data/processed/uplift_predictions_test.csv` for the business-impact
analysis.

### Campaign economics

The business-impact notebook compares policies such as:

-   no promotion;
-   targeting the top 10%, 20%, or 30% of customers by predicted uplift;
-   targeting customers with positive predicted uplift;
-   sending the promotion to everyone.

The economic analysis uses the documented \$10 product price and \$0.15
delivery cost. Because a contribution margin is not specified in the
source documentation, the notebook uses an editable **30% illustrative
default** and includes a sensitivity analysis across alternative
margins.

The resulting revenue and value calculations are scenario estimates
based on model-predicted uplift---not realized financial results. They
should not be interpreted as official IRR or NIR calculations because
formal definitions for those measures were not available in the source
material.

## Key Findings

### Observed purchase rates

  Dataset    Group         Customers   Purchases   Purchase rate
  ---------- ----------- ----------- ----------- ---------------
  Training   Promotion        42,364         721          1.702%
  Training   Control          42,170         319          0.756%
  Test       Promotion        20,748         339          1.634%
  Test       Control          20,902         141          0.675%
  Combined   Promotion        63,112       1,060          1.680%
  Combined   Control          63,072         460          0.729%

The observed Promotion-minus-Control difference is approximately **0.945
percentage points in Training** and **0.959 percentage points in Test**.
The corresponding relative lifts are approximately **125.0%** and
**142.2%**, respectively.

These descriptive results show a higher observed purchase rate in the
Promotion group in both datasets. They do not, on their own, establish
that the promotion caused the difference.

### Observed covariate balance

Standardized mean differences for the continuous variables were small
(absolute values below 0.015). Chi-square tests for the categorical
variables did not identify statistically significant differences between
groups in either Training or Test.

These checks provide evidence that the measured attributes are similar
across the observed groups. They do not establish that promotion
assignment was randomized or rule out imbalance in unobserved
characteristics.

### Model calibration and stability

Out-of-fold calibration results for the selected models:

  Group model                         Brier score   Log loss   Expected calibration error
  --------------------------------- ------------- ---------- ----------------------------
  Promotion --- Random Forest             0.01668    0.08445                      0.00343
  Control --- Logistic Regression         0.00751    0.04473                      0.00181

Across five repeated subsamples, the average Spearman correlation of
customer uplift rankings was **0.956**. The average top-decile Jaccard
overlap was **0.614**. This suggests strong overall ranking consistency,
while the moderate top-decile overlap indicates that the exact
membership of the highest-ranked segment is less stable.

On the held-out Test data, the top decile had a mean predicted uplift of
approximately **3.56 percentage points**. This is a model-based estimate
and should not be interpreted as a verified individual treatment effect.

## Repository Structure

``` text
starbucks-promotional-ab-testing/
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   │   └── Training.csv              # local data; not tracked by Git
│   │   └── Test.csv                  # local data; not tracked by Git
│   └── processed/
│       └── uplift_predictions_test.csv  # generated; not tracked by Git
├── notebooks/
│   ├── 01_business_understanding.ipynb
│   ├── 02_data_quality_and_eda.ipynb
│   ├── 03_ab_testing_analysis_final.ipynb
│   ├── 04_uplift_modeling_calibration_stability_v3.ipynb
│   └── 05_business_impact_campaign_economics.ipynb
├── sql/
├── src/
├── tests/
├── .gitignore
└── README.md
```

The raw and processed data files are excluded from version control. The
directory structure is retained in the repository; users must obtain the
source CSV files separately.

## Getting Started

### Requirements

-   Python 3.11
-   Conda or Miniforge
-   Jupyter Notebook / JupyterLab
-   Streamlit (for the dashboard)

### 1. Clone the repository

``` bash
git clone https://github.com/pesouza3/starbucks-promotional-ab-testing.git
cd starbucks-promotional-ab-testing
```

### 2. Create and activate the environment

``` bash
conda create -n starbucks-ab python=3.11 -y
conda activate starbucks-ab
```

### 3. Install dependencies

``` bash
python -m pip install pandas numpy scipy statsmodels scikit-learn matplotlib plotly streamlit jupyter ipykernel
```

### 4. Add the source data

Download `Training.csv` and `Test.csv` from the [`autoum`
repository](https://github.com/jroessler/autoum/tree/intmar) and place
both files in:

``` text
data/raw/
```

The expected paths are:

``` text
data/raw/Training.csv
data/raw/Test.csv
```

### 5. Run the notebooks in order

Start Jupyter:

``` bash
jupyter lab
```

Run notebooks `01` through `05` in order. Notebook 05 depends on the
test-set uplift predictions exported by Notebook 04, so Notebook 04 must
complete successfully before Notebook 05 is run.

### 6. Launch the dashboard

From the project root, run:

``` bash
streamlit run dashboard/app.py
```

The dashboard uses the project data and generated outputs. Make sure the
required data files and notebook outputs are available before launching
it.

## Limitations and Responsible Interpretation

1.  **Assignment mechanism is undocumented.** The available
    documentation does not establish randomized treatment assignment.
    Observed group differences should not automatically be described as
    causal effects.
2.  **Train/test split procedure is undocumented.** The analysis
    preserves the supplied split but cannot verify whether it is random,
    temporal, stratified, or otherwise constructed.
3.  **Uplift scores are model estimates.** A difference between two
    predicted probabilities is not direct evidence of an individual
    customer's causal response to treatment.
4.  **Rare outcome.** Purchase rates are low, which makes model
    evaluation and calibration particularly important.
5.  **Economic assumptions.** The contribution margin is illustrative,
    and the economic analysis does not include costs beyond the
    documented promotion delivery cost.
6.  **IRR/NIR definitions.** The original description references these
    metrics, but their formal definitions are not available in the
    source material; the project therefore reports clearly labeled
    economic proxies instead of presenting them as official IRR/NIR.
7.  **Further validation is needed.** A prospective randomized
    experiment, or reliable documentation of the original assignment
    process, would be required to support stronger causal conclusions.

## Future Improvements

-   Confirm the original promotion-assignment mechanism and the
    train/test split procedure.
-   Validate uplift estimates using an experimental holdout or an
    appropriate causal evaluation design.
-   Add uncertainty intervals and subgroup-level diagnostics.
-   Evaluate additional uplift and treatment-effect methods where the
    data and assignment design support them.
-   Confirm the business definitions of IRR and NIR with the original
    case documentation.
-   Replace illustrative contribution-margin assumptions with verified
    unit economics.
-   Add automated tests and a reproducible dependency lockfile.

## Author

**Pedro Soares Souza**

This repository is an independent analytical portfolio project based on
the publicly available dataset and its accompanying project description.
