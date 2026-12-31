# 📰 News Article Recommender

Given one news article, which article should a reader see next? I built a Python recommender that compares **1,000 articles** using their 100-dimensional vectors and returns the highest-scoring match for each one.

[View the notebook](./Project_Rishi_Das.ipynb) · [Download the vectors](./news_vectors.xlsx) · [Browse all recommendations](./article_recommendations.txt)

## 📊 Results

Two articles accounted for **99% of all recommendations**. Only 9 of the 1,000 articles appeared as a top match.

| Recommended article | Times selected | Share |
|:--|--:|--:|
| `s507` | 603 | 60.3% |
| `s559` | 387 | 38.7% |
| Other 7 articles combined | 10 | 1.0% |

**What might explain this pattern?** These two articles have the largest vector lengths in the dataset. A dot product rewards vector length as well as alignment, which can favour the same articles repeatedly. A useful next experiment would be to compare these results with cosine similarity, which removes the effect of vector length.

## 🔍 How it works

1. **Load the vectors.** pandas reads the Excel workbook. Each row represents one article, numbered `s1` through `s1000`.
2. **Score every pair.** NumPy computes the 1,000 × 1,000 similarity matrix with a single matrix multiplication.
3. **Select a match.** The notebook excludes each article from its own results and selects the highest remaining score in each row.

For example, article `s1` matched `s507` with a dot product of **0.7991**. The score ranks candidates for that article. It does not measure recommendation accuracy.

## 🚀 Run locally

Keep the notebook and workbook in the same folder. From that folder, run these commands in a terminal with Python 3 installed.

```bash
python3 -m pip install jupyterlab pandas numpy openpyxl
python3 -m jupyterlab
```

Open `Project_Rishi_Das.ipynb`, select your Python 3 kernel and choose **Run All Cells**. The notebook prints the matches and overwrites `article_recommendations.txt` with the latest results.

**Author** · Rishi Raj Das
