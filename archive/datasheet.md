# Datasheet: Sleep Health & Lifestyle: 10,000 People

## Motivation

**What is this dataset for?**
Practicing classification, regression and exploratory analysis on adults with sleep, stress and lifestyle measures. Primary target `sleep_disorder`; secondary target `daytime_fatigue_score`.

**Why was it created?**
Many public tabular datasets lack a clean target or are full of missing values. This one is complete, documented and leakage-aware.

## Composition

**What do the instances represent?**
Each row is one synthetic adult sleep and lifestyle profile. No real entities are described.

**How many instances?** 10,000

**What data does each instance consist of?**
20 columns: identifiers (person_id), features, outcome columns (daytime_fatigue_score, sleep_disorder).

**Is there a label or target?**
Yes. `sleep_disorder` is binary (25.0% positive); `daytime_fatigue_score` is continuous and right-skewed (log-transform recommended).

**Missing data?** None.

**Recommended splits:** random stratified split on `sleep_disorder`; rows are independent.

## Collection Process

**How was the data created?**
Synthetically generated with NumPy/pandas (seed 2601). A latent quality variable and context variables drive the features; outcomes are derived with logistic / log-normal links plus noise. `sleep_disorder` = 1 for a person flagged with a sleep disorder (about 25%).

## Preprocessing

None. Data is generated in its final format.

## Uses

**Suitable:** teaching, benchmarking, notebooks, EDA practice, evaluating leakage-awareness.
**Not suitable:** drawing conclusions about real people, real-world forecasting, or commercial decisions.

## Limitations

Relationships are programmatic and cleaner than real-world data. Names are random and not real. Outcome columns are deterministic-ish functions of the latent variables, so do not use them as features for `sleep_disorder`.

## Distribution and License

CC0 Public Domain.

## Maintenance

Maintained by the author on Kaggle (vedauv).
