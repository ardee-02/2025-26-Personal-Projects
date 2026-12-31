# Data Science & Analytics Portfolio · 2025–2026

I’m **[Rishi Raj Das](https://github.com/ardee-02)**, a Data Science and Analytics student at Seneca Polytechnic in Toronto. These 10 individual and team projects explore questions like why a recommender keeps picking the same two articles and whether a fourth elevator is worth another $100,000.

**[Try my live R dashboard ↗](https://dvpzhu-rishi0raj-das.shinyapps.io/Apple-Sales-Visualization-Dashboard/)** · **[Watch my neural network walkthrough ↗](https://youtu.be/bXRcND_xw8U)** · **[Explore the hospital database diagram](./Hospital-Operations-SQL/docs/hospital-erd.svg)**

## Analytics & data engineering

| Project | Highlights | Skill tags |
|:---|:---|:---|
| [Apple Sales Dashboard](./Apple-Sales-Dashboard/) | Mac accounted for **46.4% of revenue** on just 16.3% of units sold. Explore the split by product, then compare sales channels and customer returns. | `R` `Shiny` `Data Visualization` |
| [Hospital Operations](./Hospital-Operations-SQL/) | How do you combine appointment and prescription costs without double counting? I designed a seven-table database and wrote **20 reporting queries** covering costs, staffing and inventory. | `Oracle SQL` `Data Modelling` `Joins` |
| [Stock Market Analytics](./PySpark-Stock-Analytics/) | Tesla moved at least 2% from open to close on **38 of 100 trading days**, compared with 12 for Apple. I also built a live quote tracker. | `PySpark` `Databricks` `Window Functions` |
| [Global Superstore Sales](./Global-Superstore-Analysis/) | Technology made up 18.5% of order lines but generated **36.6% of revenue**. Our team analysed 9,800 lines and compared four sales forecasting methods. | `Excel` `PivotTables` `Forecasting` |

## Machine learning & simulation

| Project | Highlights | Skill tags |
|:---|:---|:---|
| [Legendary Pokémon Classification](./Legendary-Pokemon-Classification/) | Predicting “ordinary” every time gives **91.3% accuracy** and misses every legendary. I tested regularization, screened for label leakage and compared precision with recall. | `PyTorch` `Neural Networks` `Classification` |
| [I-94 Traffic Prediction](./I94-Traffic-Prediction-MachineLearning/) | We tested **18 configurations** to predict hourly traffic. Adding polynomial weather features improved cross-validation RMSE by just 0.40 vehicles per hour over linear regression. | `scikit-learn` `Regression` `Cross-Validation` |
| [Elevator Capacity Planning](./Elevator-Capacity-Planning-Simulation/) | As simulation architect, I modelled queues and elevator dispatch. Across **120 runs**, our team found that adding a third elevator cut the 90th-percentile wait by 75.1% at baseline demand. | `Python` `SimPy` `Simulation` |

## Natural language processing & recommendations

| Project | Highlights | Skill tags |
|:---|:---|:---|
| [CNN News Topic Modelling](./CNN-News-Topic-Modelling/) | I used LDA to identify themes in **37,911 articles**, then tracked the shift from rugby to the Tokyo Olympics in a 6,000-article sample. | `NLP` `Gensim` `Topic Modelling` |
| [News Article Recommender](./New-Article-Recommender/) | Two stories received **99% of the recommendations** across 1,000 articles. The two stories also had the longest vectors, which can inflate dot-product scores. | `Python` `NumPy` `Recommender Systems` |
| [Text Frequency Analysis](./Python-Text-Frequency-Analysis/) | Four of the ten most common word pairs in *A Christmas Carol* came entirely from illustration notes. I compared phrase rankings before and after removing those notes. | `Python` `Text Mining` `Data Cleaning` |

## Two decisions behind the numbers

| [How many cases should a reviewer check?](./Legendary-Pokemon-Classification/) | [When does a fourth elevator help?](./Elevator-Capacity-Planning-Simulation/) |
|:---|:---|
| [![Precision rises and recall falls as the classification threshold increases.](./Legendary-Pokemon-Classification/assets/thresholds.png)](./Legendary-Pokemon-Classification/assets/thresholds.png) | [![Installation cost and 90th-percentile wait for one to four elevators at three demand levels.](./Elevator-Capacity-Planning-Simulation/assets/elevator_cost_vs_wait.webp)](./Elevator-Capacity-Planning-Simulation/assets/elevator_cost_vs_wait.webp) |
| At a threshold of 0.70 instead of 0.50, Model B raised **43 fewer false alarms** but missed five more legendaries. | At 20% above baseline demand, only **four elevators** kept the 90th-percentile wait under two minutes. |
