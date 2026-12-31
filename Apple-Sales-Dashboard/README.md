# Apple Sales Dashboard in R

**[Launch the live Shiny dashboard ↗](https://dvpzhu-rishi0raj-das.shinyapps.io/Apple-Sales-Visualization-Dashboard/)** · [View the R Markdown source](./Apple-Sales-Visualization-Dashboard.Rmd) · [Download the CSV](./apple_global_sales_dataset.csv)

**Rishi Raj Das** · R · Shiny · dplyr · ggplot2 · Plotly · DT · flexdashboard

Which products drive revenue, and which sell the most units? I built and deployed an interactive R dashboard that lets users compare product categories, explore sales channels and inspect individual transactions in a browser.

| Period | Transactions | Countries | Units sold | Revenue (USD) |
|:---|---:|---:|---:|---:|
| 2022–2024 | 11,500 | 47 | 23,270 | $18,035,669.25 |

## Mac led revenue. iPhone led unit sales.

In this dataset, **Mac generated 46.4% of revenue from 16.3% of units sold**. The iPhone led volume with 6,908 units. Accessories ranked second by volume but contributed just 3.2% of revenue. A sales team tracking revenue alone would miss the volume of accessories sold.

![Comparison of revenue and unit shares across six categories. Accessories account for 22.8% of units and 3.2% of revenue.](./assets/category-mix.png)

<details>
<summary>Reproduce the chart percentages in R</summary>

This comparison extends the dashboard’s category analysis using the same CSV. Run it from the project folder after installing the packages below.

```r
library(dplyr)

read.csv("apple_global_sales_dataset.csv") %>%
  group_by(category) %>%
  summarise(
    revenue = sum(revenue_usd, na.rm = TRUE),
    units = sum(units_sold, na.rm = TRUE),
    .groups = "drop"
  ) %>%
  mutate(
    revenue_pct = round(100 * revenue / sum(revenue), 1),
    units_pct = round(100 * units / sum(units), 1)
  ) %>%
  arrange(desc(revenue))
```

</details>

## Explore the dashboard

- **Metrics and Data Overview** — Change the row count from 500 to 11,500. Shiny updates both gauges and the searchable **DT** table. The worldwide summary figures always use the full dataset.
- **Interactive Visualizations** — Hover over the annual revenue line to see the dip in 2023 and the **7.5% recovery in 2024**. Compare revenue across six product categories and ten selected countries.
- **Insights Storyboard** — Compare units sold across six sales channels, then view counts of kept, returned and exchanged orders for each customer segment.

## How I used R

I used **dplyr** to group transactions, calculate sales totals and rank channels by units sold. I built charts with **ggplot2** and added hover details with **Plotly**. In **R Markdown**, I used **flexdashboard** to organize the three views and Shiny’s `input$rows`, `renderGauge()` and `renderDT()` to connect one input to multiple outputs. I published the app on **shinyapps.io**.

## Run locally

Keep the R Markdown file and CSV together. From the project folder, run these commands in the RStudio console.

```r
install.packages(c("rmarkdown", "flexdashboard", "shiny", "dplyr",
                   "ggplot2", "plotly", "DT", "scales"))
rmarkdown::run("Apple-Sales-Visualization-Dashboard.Rmd")
```

*Figures describe the supplied dataset. Revenue sums all recorded sales, including orders marked as returned or exchanged.*
