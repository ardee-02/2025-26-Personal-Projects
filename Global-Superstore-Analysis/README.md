# Global Superstore | Retail Sales Analysis in Excel

**Which product category brought in the most revenue?** Technology led with **$827,456** despite appearing on just **18.5% of order lines**. An average Technology line was worth nearly four times as much as an Office Supplies line.

[Excel workbook](./BDA100_Project_Final.xlsx) · [Project report](./BDA100_Project_Report.pdf) · [Presentation](./BDA100_Project_Final.pptx) · [Kaggle dataset](https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting/data)

## 📊 Highlights

We analysed **9,800 line items across 4,922 U.S. orders** from 2015 to 2018. A single order can include several products, so we compared each category’s share of order lines with its share of revenue.

| Category | Share of order lines | Share of revenue | Average sales per line |
|:--|--:|--:|--:|
| Technology | 18.5% | **36.6%** | $456.40 |
| Furniture | 21.2% | 32.2% | $350.65 |
| Office Supplies | **60.3%** | 31.2% | $119.38 |

To recreate the table, insert a PivotTable using `Dataset_1 (2)`. Put `Category` in Rows. In Values, count `Row ID`, sum `Sales` and average `Sales`. Show the first two values as **% of Grand Total**.

## 🔎 Explore the workbook

The workbook includes all data. In Microsoft Excel, select a sheet and type the cell reference into the Name Box to jump to a result.

- **`Descriptive_Stats` → `Y1`** · Explore the PivotTable by product subcategory. Compare phones and chairs, the two highest sellers by revenue.
- **`Linear_Regression` → `H2`** · Inspect the sales–profit regression (R² = 0.7702). The workbook calculates profit from sales, so the fit illustrates how the formula behaves.
- **`Time_Series` → `X44`** · Compare forecast errors for the naïve method, historical average, three-month moving average and exponential smoothing.

> **Forecast limitation**  
> Exponential smoothing had the lowest reported mean absolute error. However, monthly sales in `Time_Series` add up to $3,944,978, compared with $2,261,537 in the source data. Reconcile those totals before using the forecast for inventory planning.

## 👥 Project team

**Rishi Raj Das**, **Luka Lazarev** and **Duy Bao Khang Nguyen**  
Seneca Polytechnic · BDA100NAA, Introduction to Data Science · Group 2
