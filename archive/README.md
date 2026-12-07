# Sleep Health & Lifestyle: 10,000 People

> **Synthetic dataset.** Every row was generated with Python to mimic adults with sleep, stress and lifestyle measures. It contains no real people and no personal data. Patterns reflect how the generator was built, not the real world. This is a statistical simulation, not a medical, psychological or HR study. Do not use it to draw conclusions about real people.

## What is this?

A adult sleep and lifestyle profile dataset with a clear prediction target. **10,000 rows, 20 columns, one CSV (~783 kB).** `sleep_disorder` = 1 for a person flagged with a sleep disorder (about 25%).

## Why should you use it?

- **Clean, complete data**: no missing values, no joins needed
- **Two targets**: `sleep_disorder` (classification) and `daytime_fatigue_score` (regression)
- **Leakage practice**: outcome columns are clearly separated so you can practice avoiding target leakage
- **Fast to start, still interesting**: nonlinear effects, interactions and noise, so tuned models beat simple baselines
- **Universal appeal**: a relatable topic that is easy to explain and visualize

## Columns

| Column | Type | Description |
|--------|------|-------------|
| `person_id` | int | Unique identifier |
| `age` | int | Age in years (18-80) |
| `gender` | int | Female, Male or Non-binary |
| `occupation` | int | Occupation group (11 groups) |
| `work_hours_week` | float | Work hours per week |
| `shift_work` | int | 1 if works night or rotating shifts |
| `stress_level` | int | Self-rated stress (1-10) |
| `bmi` | float | Body mass index |
| `smoker` | int | 1 if a smoker |
| `alcohol_drinks_week` | int | Alcoholic drinks per week |
| `caffeine_mg_day` | int | Caffeine in mg per day |
| `screen_min_before_bed` | int | Screen minutes in the hour before bed (0-240) |
| `exercise_min_week` | int | Exercise minutes per week |
| `steps_per_day` | int | Average daily steps |
| `resting_heart_rate` | int | Resting heart rate (bpm) |
| `bedtime_hour` | float | Usual bedtime on a 24h+ clock (25.0 = 1 am) |
| `sleep_hours` | float | Average sleep duration in hours |
| `sleep_quality` | int | Self-rated sleep quality (1-10) |
| `daytime_fatigue_score` | float | Daytime fatigue 0-100 (regression target, outcome) |
| `sleep_disorder` | int | **Classification target**: 1 if a sleep disorder is flagged |

**Outcome columns (do not use as features when predicting `sleep_disorder`):** `daytime_fatigue_score`, `sleep_disorder`

## Suggested Tasks

- **Classification:** predict `sleep_disorder` (drop `daytime_fatigue_score`)
- **Regression:** predict `daytime_fatigue_score`
- **Analysis:** how much do caffeine, screens and stress each cut sleep hours?
- **Occupations:** which jobs have the worst sleep, and why?
- **Interpretable ML:** build a transparent logistic model and compare with boosting

## Quick Start

```python
import pandas as pd

df = pd.read_csv("sleep_health_lifestyle.csv")
print(df.shape)
print(f"Positive rate of sleep_disorder: {df['sleep_disorder'].mean():.1%}")

outcomes = ['daytime_fatigue_score', 'sleep_disorder']
X = df.drop(columns=['person_id'] + outcomes)   # 17 launch-time features
y = df["sleep_disorder"]
```

## How the data was generated

A hidden "quality" variable plus marketing/context variables drive the features, and the outcomes follow from them through logistic and log-normal relationships with random noise. Random seed: 2601. Treat conclusions as properties of the generator, which makes this a good sandbox for practicing modelling, EDA and evaluation.

## License

CC0 Public Domain
