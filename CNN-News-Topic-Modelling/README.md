# How CNN news topics changed over time

**[Explore the executed notebook](./BDM550-Final%20Project-RishiRajDas.ipynb)** · [Dataset on Kaggle](https://www.kaggle.com/datasets/hadasu92/cnn-articles-after-basic-cleaning) · [All seven figures](./assets/)

**Rishi Raj Das** · Natural language processing · Python · Gensim · NLTK · pandas · Matplotlib

A news topic can become more prominent even when its vocabulary stays familiar. It can also keep a similar share of coverage while the words that define it change. I used **unsupervised topic modelling** to measure both patterns across CNN articles.

The clearest shift came in early 2020. The topic associated with pandemic coverage rose from **3.0% to 20.6%** of average article weight in six months. In contrast, the international sports topic began and ended the study near 5%, even as *Tokyo* rose to second place among its leading terms.

| Analysis | Articles | Vocabulary | Model |
|:---|---:|---:|:---|
| Archive overview, 2011–2022 | 37,911 | 10,000 stems | Gensim `LdaModel` · 6 topics |
| Change over time, 2019–2021 | 6,000 | 3,000 stems | Gensim `LdaSeqModel` · 8 topics |

## What changed between 2019 and 2021?

I sampled 1,000 articles without replacement from each of six half-year periods. A single dynamic model linked the periods so I could track each topic over time. The orange dot marks its peak.

![Eight topic trajectories across six half-years. D3 peaks in early 2020, while D2 declines overall.](./assets/05-topic-trends.png)

**How to read the chart** · Each article can contain several topics. A 20.6% share means that the model assigned D3 an average weight of 0.206 across the sampled articles. Counting articles that mention COVID-19 would answer a different question.

| Topic | First half of 2019 | First half of 2020 | Second half of 2021 | Interpretation |
|:---|---:|---:|---:|:---|
| D3 · Pandemic-related coverage | 3.5% | 20.6% | 11.2% | The topic receded after its peak but ended above its starting level. |
| D2 · Racing, golf and tennis | 14.1% | 9.3% | 8.6% | Its share fell even though nine of its ten leading stems persisted across the endpoints. |
| D8 · International sport | 5.1% | 4.0% | 5.7% | The endpoint shares were similar, but the vocabulary shifted from rugby toward the Tokyo Olympics. |

### Measuring changes in vocabulary

I compared each topic’s ten leading stems across adjacent periods using **Jaccard distance**. The largest change occurred in D4 between late 2019 and early 2020. Eight stems stayed in both lists, giving a distance of 1 − 8/12 = **0.333**.

![Heatmap of Jaccard distances. The largest value is 0.333 for D4 between 2019 H2 and 2020 H1.](./assets/06-vocabulary-shifts.png)

<details>
<summary>Why track word probabilities as well as top-ten membership?</summary>

Jaccard distance ignores word order and probability. A stem can become more important without entering or leaving the top ten. The curves below show changes in the probability of individual stems within D3 and D2.

![Within-topic probabilities for coronavirus, covid and health in D3, and race, win and open in D2.](./assets/07-word-probabilities.png)

Gensim estimates the periods jointly. An early probability for a term such as *covid* does not establish that the term appeared in a 2019 article.

</details>

## How I selected the archive model

I trained five **Latent Dirichlet Allocation (LDA)** models on the same 37,911 articles. I evaluated word co-occurrence using `c_v` coherence on the same seeded sample of 6,000 articles for every candidate, then compared vocabulary diversity and inspected representative headlines.

![Mean coherence across five topic counts. Six topics scored 0.629 and ten topics scored 0.623.](./assets/01-model-selection.png)

**Six topics** produced the highest mean coherence (0.629) and top-word diversity (0.817). The lead over ten topics was only 0.006 in coherence. Reading the top words helped resolve the choice because two of the ten-topic model’s sports clusters shared many of the same terms.

![Average topic weights across the full corpus. Pandemic and social impacts leads at 21.4%, followed by Russia–Ukraine and public security at 19.9%.](./assets/03-topic-shares.png)

The most prevalent topic was also the least coherent. **Pandemic and social impacts** accounted for 21.4% of average weight but mixed public health with broad terms such as *work* and *home*. **Russia–Ukraine and public security** had a smaller share (19.9%) and more cohesive vocabulary (0.713 versus 0.434).

<details>
<summary>Inspect the leading stems behind all six labels</summary>

![Five highest-probability stems for each of six static topics, including three distinct sports clusters.](./assets/02-topic-terms.png)

I assigned labels after inspecting the stems and high-weight articles. The static and dynamic models learn their own topics, so their topic numbers are independent.

</details>

## Building the text corpus

1. **Reconcile releases.** I matched two CSVs by URL and found 4,041 shared stories. Nine matched bodies differed. I used the larger release for modelling so each story had one consistent version.
2. **Clean and tokenize.** I removed 26 blank bodies, 11 duplicate bodies and one article with no usable tokens. I stripped CNN navigation text, extracted alphabetic tokens with regular expressions, removed stop words and applied NLTK’s English Snowball stemmer.
3. **Vectorize.** I used Gensim dictionaries and `doc2bow` to convert each article into sparse term counts. Only article bodies supplied words to the models. Dates defined time periods, while headlines and publisher categories helped interpret the results.
4. **Validate.** I checked URL uniqueness, chronological order, document counts per period and whether the topic and word probabilities summed to one.

<details>
<summary>View archive coverage and sampling decisions</summary>

![Annual coverage of the archive and eligible versus sampled records for each half-year.](./assets/04-corpus-coverage.png)

Of 14,031 eligible articles from 2019–2021, I sampled 6,000 for the dynamic fit. Equal sample sizes give each period the same number of documents, but the mix of categories still changes. The separate 6,000-article coherence sample comes from the wider archive.

</details>

## Reproduce the analysis

The notebook includes saved outputs for review without training. To rerun it, place both releases of [CNN News Articles from 2011 to 2022](https://www.kaggle.com/datasets/hadasu92/cnn-articles-after-basic-cleaning) beside the notebook or together in `upload/`. The raw CSVs are excluded from this repository.

| Exact filename | Rows | Purpose |
|:---|---:|:---|
| `CNN_Articels_clean.csv` | 4,076 | Compare releases |
| `CNN_Articels_clean(1).csv` | 37,949 | Compare releases and train both models |

From the project folder, install the [dependencies](./requirements.txt), open the notebook and select **Run All Cells**.

```bash
python -m pip install -r requirements.txt
python -m jupyterlab "BDM550-Final Project-RishiRajDas.ipynb"
```

<details>
<summary>Only have the 37,949-row archive?</summary>

Run the imports, then run the following in a new cell in place of the file comparison cell. Set the path to your local copy. Continue from **Preprocessing and document alignment**. This skips the release comparison while preserving the modelling input.

```python
archive = pd.read_csv("CNN_Articels_clean(1).csv", keep_default_na=False)
assert len(archive) == 37_949
```

</details>

**Limitations** · The results describe one publisher’s archive and one random seed. Stemming and bag-of-words features discard word order, and the dynamic model smooths changes across periods. The saved run includes Gensim convergence warnings. Repeating the analysis with more training passes and different seeds would help test the stability of the topics.
