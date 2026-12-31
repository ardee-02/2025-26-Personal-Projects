# Predicting hourly traffic on I-94 with Python

**How much does a more complex model improve traffic predictions?** On westbound I-94 between Minneapolis and St. Paul, adding polynomial weather features reduced cross-validation RMSE by just **0.40 vehicles per hour** compared with linear regression. The simpler model captured nearly the same patterns.

[Explore the notebook](./BDA500_Group10_Project.ipynb) · [Read the report](./BDA500_Group10_Project_Report.pdf) · [Compare all 18 configurations](./BDA500_Group10_Model_Comparison.xlsx) · [Download the data](./[Metro_Interstate_Traffic_Volume.csv](https://www.kaggle.com/code/ramyahr/metro-interstate-traffic-volume/input))

**BDA500 · Group 10** · Rishi Raj Das, Duy Bao Khang Nguyen and Luka Lazarev

## When is traffic heaviest?

Across observations from 2012 to 2018, average traffic rose from **371 vehicles per hour at 3 a.m.** to **5,664 at 4 p.m.** Weekdays averaged about 962 more vehicles per hour than weekends. These patterns led us to encode hour and day of week as categories so the model could learn separate morning and evening peaks.

| Hourly pattern | Weekday and weekend traffic |
|:---:|:---:|
| ![Average traffic by hour with peaks at 7 a.m. and 4 p.m.](./assets/hourly-traffic.png) | ![Average traffic by day of week, with the lowest volume on Sunday.](./assets/weekday-traffic.png) |

## How we built and evaluated the models

- **Data quality** — Using pandas, we removed 10 implausible temperature readings and 17 exact duplicates, leaving **48,177 records** from 48,204 raw rows.
- **Feature engineering** — We extracted calendar and holiday indicators, applied `log1p` to rainfall and tested degree-three interactions among temperature, transformed rainfall and cloud cover.
- **Model validation** — We used scikit-learn’s `Pipeline` and `ColumnTransformer` to fit imputation, scaling and one-hot encoding within each training fold. Three models, three test sizes and two random seeds yielded **18 configurations and 90 validation fits**.

## Results

We selected the configuration with the lowest variation in RMSE across five folds, using mean RMSE to break ties. Each model’s most consistent configuration used a 90/10 split and seed 42.

| Model | Mean MAE | Mean RMSE | RMSE standard deviation | Mean R² |
|:---|---:|---:|---:|---:|
| **Polynomial regression, degree 3** | **586.51** | **810.34** | **4.80** | **0.8336** |
| Ridge regression, α = 1 | 587.71 | 810.71 | 5.56 | 0.8334 |
| Linear regression | 587.52 | 810.74 | 5.53 | 0.8334 |

On **4,818 test records**, the selected polynomial model achieved **R² = 0.8339**, **MAE = 592.92** and **RMSE = 810.69**. Its predictions missed the observed count by about 593 vehicles per hour on average.

| Actual versus predicted | Residuals |
|:---:|:---:|
| ![Predicted traffic plotted against observed traffic with a dashed line for perfect predictions.](./assets/actual-vs-predicted.png) | ![Residuals show large negative errors when the model predicts heavy traffic but measured counts are low.](./assets/residuals.png) |

**Where the model struggled.** All ten largest errors were overestimates. In one Saturday afternoon observation, the model predicted 4,557 vehicles and the sensor recorded seven. A gap that large warrants checking incident and sensor logs before drawing conclusions.

**What to test next.** The random split placed 1,239 test records at timestamps also present in training. To evaluate future forecasting, keep each timestamp together and reserve the latest months for testing.

<details>
<summary>Check timestamp overlap and negative predictions</summary>

Run this diagnostic after the final evaluation cell. In the reproduced run, 1,239 test rows shared a training timestamp and 178 predictions fell below zero. A model constrained to nonnegative counts would be worth comparing.

```python
train_times = df.loc[X_train_final.index, "date_time"]
test_times = df.loc[X_test_final.index, "date_time"]

print("Test rows sharing a training timestamp", test_times.isin(train_times).sum())
print("Negative predictions", (y_pred < 0).sum())
```

</details>

## Run locally

From the project folder, use Python 3.12 and install the [dependencies](./requirements.txt).

```bash
python -m pip install -r requirements.txt
python -m jupyterlab BDA500_Group10_Project.ipynb
```

Keep the CSV beside the notebook and select **Run All Cells**. The final cell overwrites the comparison workbook in that folder.

**Data source** · John Hogue (2019), [Metro Interstate Traffic Volume](https://doi.org/10.24432/C5X60B), UCI Machine Learning Repository · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
