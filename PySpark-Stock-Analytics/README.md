# Stock Market Analytics with PySpark

**TSLA moved at least 2% from open to close in 38 of 100 sessions. AAPL did so in just 12.** I used PySpark to compare five stocks across the same trading dates, then built a live AAPL quote tracker with the Finnhub API.

[Open the Databricks notebook](./stock_all_api_final_plz_no_more%281%29%281%29.ipynb) · [Explore the data](./data/) · **Rishi Raj Das**

> [!IMPORTANT]
> **Databricks Environment Notice**
>
> This project was developed and executed on **Databricks** using Apache Spark and PySpark. For the best experience and compatibility, running this notebook within the Databricks environment is recommended.
>
> If you would like to run this project yourself, feel free to create a free account using [Databricks Free Edition](https://www.databricks.com/learn/free-edition).

> [!NOTE]
> **Visualization & Plot Rendering Notice**
>
> The visualizations in this notebook were created using Plotly, Matplotlib, and Databricks-native display functionality, including `display(fig)`. As a result, some interactive visualizations and live-updating plots may not render correctly in other IDEs or GitHub's notebook preview.
>
> Static versions of the original visualizations are included in this README for accessibility and reference.

## Which stocks made the biggest moves?

I calculated each session’s open-to-close percentage change, rounded it to two decimal places and grouped it into one of five bands. **TSLA had 20 sharp losses and 18 sharp gains.** AAPL had seven and five, respectively. In this chart, green indicates losses and red indicates gains.

![Stacked bars comparing the five movement bands for AAPL, AMZN, GOOGL, MSFT and TSLA. TSLA had the most sharp moves in both directions.](./assets/daily-return-distribution.png)

## How did closing prices compare with recent trends?

On March 26, 2026, **all five stocks closed below their 20-session moving averages**. MSFT had the widest percentage gap, closing at $365.97 against an average of $394.62, or 7.3% below it.

![Solid lines show daily closing prices for five stocks. Dashed lines show each stock’s trailing 20-session average.](./assets/close-and-ma20.png)

I used a Spark window partitioned by ticker and ordered by date. Each average includes the current close and up to 19 previous closes, so the first 19 sessions use a shorter history.

## Live AAPL quote tracking

The tracker polls Finnhub, calculates the change from the previous quote and appends each observation to a Spark DataFrame with `unionByName()`. All three saved quotes were **$253.50**, so the line stays flat as the chart updates.

| First quote | Second quote | Third quote |
|:---:|:---:|:---:|
| ![First AAPL quote at $253.50](./assets/aapl-quote-1.png) | ![Two identical AAPL quotes](./assets/aapl-quote-2.png) | ![Three identical AAPL quotes](./assets/aapl-quote-3.png) |

## Data preparation and reporting

- **Data quality** — I loaded five CSVs with an explicit Spark schema, parsed dates and filtered out duplicates and incomplete rows. Despite the `5yr` filenames, the files contain 500 records covering October 31, 2025 through March 26, 2026.
- **Monthly reporting** — I used `groupBy()` and `agg()` to report each ticker’s mean daily return alongside its session count. October has only one session per ticker, so its average reflects a single day.

## Run in Databricks

1. Import the notebook, attach it to Spark compute and upload the five CSVs from [data](./data/) to `/Workspace/data/`.
2. Run through the moving-average chart for the historical analysis. No API key is required.
3. For live quotes, replace the `API_KEY` placeholder only in a private copy with your [Finnhub](https://finnhub.io/) key. Run the final cell and stop it manually when finished. Keep your key out of GitHub.
