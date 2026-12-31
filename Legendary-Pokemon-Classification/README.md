# Predicting Legendary Pokémon with PyTorch

**[▶ Watch Rishi’s presentation](https://youtu.be/bXRcND_xw8U)** · [Open the notebook](./BDA500_Project2_Group10_PokemonLegendary_NN.ipynb) · [Read the technical report](./BDA500_Group10_Legendary_Pokemon_Technical_Report.pdf) · [Explore predictions](./pokemon_predictions.csv) · [Dataset Used (Kaggle)](https://www.kaggle.com/datasets/maca11/all-pokemon-dataset)

A classifier that labels every Pokémon as ordinary scores **91.3% accuracy** on this dataset. It also misses all 70 legendaries. **How many rare cases can a neural network find, and how many false alarms will a reviewer have to check?**

We compared two multilayer perceptrons (MLPs) using battle stats, types and physical traits. Across 801 out-of-fold predictions, Model B found **65 of 70 legendaries** at a threshold of 0.50. Raising the threshold to 0.70 reduced the review list from **159 to 111** Pokémon, at the cost of five additional misses.

## Individual video demonstrations and presentations

**BDA500 · Group 10** · The [technical report](./BDA500_Group10_Legendary_Pokemon_Technical_Report.pdf) documents individual contributions on page 11.

| Presenter | Project contribution | Watch on YouTube |
|:---|:---|:---|
| **Rishi Raj Das** | Regularization, model selection, cross-validation, leakage testing and error analysis | [Predicting legendary Pokémon with neural networks](https://youtu.be/bXRcND_xw8U) |
| Luka Lazarev | Data quality, feature engineering, tensor preparation and baseline architecture | [pk machine learning](https://www.youtube.com/watch?v=79GjgvV7yb0) |
| Khang Nguyen | Training loop, architecture and optimizer experiments, early stopping and baseline evaluation | [KhangNguyen ML Project2](https://www.youtube.com/watch?v=Z6msEc81uUY) |

## My contribution · Rishi Raj Das

I handled regularization and model evaluation in **notebook cells 64–81**. I compared training and validation curves, ranked four candidates by cross-validated F1, tested five potential sources of label leakage and exported a prediction for every Pokémon.

### How much training was too much?

I trained six networks with the same 128–64 hidden layers, varying dropout (0%, 20%, 50%) and L2 weight decay (0 or 0.01). Measuring each run at epochs 20, 50 and 100 gave **18 comparisons**.

![Six training and validation loss curves show widening gaps as training continues. The lower row includes weight decay.](./assets/regularization-curves.png)

With 20% dropout and 0.01 weight decay, validation loss was lowest at epoch 20, but validation F1 peaked later. The checkpoint choice depended on which metric I wanted to improve.

| Epoch | Training loss | Validation loss | Validation F1 |
|---:|---:|---:|---:|
| 20 | 0.1359 | **0.4920** | 0.6957 |
| 50 | 0.0476 | 0.8201 | **0.7273** |
| 100 | 0.0246 | 1.4035 | 0.6667 |

<details>
<summary>See the loss gaps across all six regularization settings</summary>

![Heatmaps of validation minus training loss at epochs 50 and 100 for each dropout and weight decay pair.](./assets/loss-gaps.png)

At epoch 100, adding weight decay alone reduced validation loss from 3.4431 to 1.4087. Using 20% dropout alone raised it to 3.8868. All six configurations developed wider loss gaps over time, supporting the use of early stopping.

</details>

### Choosing Model B

I ranked four alternatives using **five-fold stratified cross-validation on the 680 development rows**. Each fold reserved an internal validation set for early stopping. At a 0.50 threshold, the leading candidate scored **0.6176 mean F1**, narrowly ahead of the wider 128–128 network at 0.6155.

Both final networks had **6,657 trainable parameters**. The selected model kept the baseline’s layer widths and changed how the network learned.

| Training choice | Model A · Baseline | Model B · Selected candidate |
|:---|:---|:---|
| Input → hidden layers → output | 70 → 64 → 32 → 1 | 70 → 64 → 32 → 1 |
| Activation | ReLU | LeakyReLU |
| Optimizer | Adam, learning rate 0.001 | SGD, learning rate 0.01, momentum 0.9 |
| Batch size | 64 | 32 |
| Dropout / weight decay | 0 / 0 | 0.20 / 0.01 |
| Learning rate | Fixed | Halved on a validation loss plateau |
| Best checkpoint | Epoch 20 | Epoch 7 |

![Model A and B learning curves alongside Model B’s learning rate schedule.](./assets/learning-curves.png)

## Which model would you use?

On the **121-row test split**, Model B found one additional legendary and produced six additional false positives. **Model A** is the better choice when review time is scarce. **Model B** is useful for screening when missing a legendary is more costly.

| Test metric at 0.50 | Model A | Model B |
|:---|---:|---:|
| Legendaries detected | 7 of 11 | **8 of 11** |
| False positives | **3** | 9 |
| Precision | **70.0%** | 47.1% |
| Recall | 63.6% | **72.7%** |
| F1 | **0.6667** | 0.5714 |
| ROC-AUC | 0.9066 | **0.9397** |
| Average precision | 0.6281 | **0.7074** |

![Test confusion matrices for both models and their ROC curves. Model B missed three legendaries and Model A missed four.](./assets/test-comparison.png)

### How stable was that result?

With just 11 positives, a single detection changes test recall by 9.1 percentage points. I also compared the models across **five stratified folds of all 801 records**. Model B had higher mean recall and F1 across those folds, although Model A had higher F1 on the single test split.

| Five-fold mean ± standard deviation | Model A | Model B |
|:---|---:|---:|
| Precision | 0.4097 ± 0.0657 | 0.4296 ± 0.0923 |
| Recall | 0.8143 ± 0.1083 | 0.9286 ± 0.0714 |
| F1 | 0.5409 ± 0.0634 | 0.5789 ± 0.0713 |

<details>
<summary>View variability across folds and evaluation limits</summary>

![Boxplots of precision, recall, F1, ROC-AUC and average precision for both models over five folds.](./assets/fold-comparison.png)

The candidate ranking excluded the test rows. An earlier regularization comparison also examined test scores, and the full-data folds reuse development records. A new generation held out from all experiments would provide a stronger check on generalization.

</details>

## What happens when we change the decision threshold?

Each row in [pokemon_predictions.csv](./pokemon_predictions.csv) has a score from a Model B fit that excluded that row. Pooling those predictions measures the size of the review list across the entire dataset.

| Threshold | Flagged | Found | False alarms | Missed | Precision | Recall | F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.50 | 159 | 65 | 94 | 5 | 40.9% | 92.9% | 0.568 |
| 0.60 | 138 | 63 | 75 | 7 | 45.7% | 90.0% | 0.606 |
| 0.70 | 111 | 60 | 51 | 10 | 54.1% | 85.7% | **0.663** |
| 0.80 | 85 | 49 | 36 | 21 | 57.6% | 70.0% | 0.632 |

![Precision rises while recall falls, with the highest observed F1 at a threshold of 0.70.](./assets/thresholds.png)

**0.70 had the highest F1 among the seven thresholds tested.** This was an exploratory comparison. At 0.50, pooled F1 was 0.5677, while averaging F1 separately across folds gave 0.5789.

<details>
<summary>Reproduce the review counts without retraining</summary>

Run this Python snippet in the project folder with pandas installed. The CSV stores scores rounded to four decimals.

```python
import pandas as pd

df = pd.read_csv("pokemon_predictions.csv")
actual = df["is_legendary"].eq(1)

rows = []
for cutoff in (0.50, 0.60, 0.70, 0.80):
    flagged = df["prob_legendary"].ge(cutoff)
    rows.append({
        "threshold": cutoff,
        "flagged": flagged.sum(),
        "found": (flagged & actual).sum(),
        "false_alarms": (flagged & ~actual).sum(),
        "missed": (~flagged & actual).sum(),
    })

print(pd.DataFrame(rows).to_string(index=False))
```

</details>

## Data quality and feature leakage

We used [The Complete Pokémon Dataset](https://www.kaggle.com/datasets/rounakbanik/pokemon) by Rounak Banik. The [source CSV](./pokemon.csv) covers seven generations and 41 columns. The [data dictionary](./data_dictionary.csv) explains which columns we used, excluded or reserved for the leakage audit.

![Class imbalance, base stat totals by class and legendary prevalence across generations 1–7.](./assets/class-distribution.png)

- **Preprocessing** — We stratified the data into 559 training, 121 validation and 121 test rows. We fit median imputation and standardization on training rows and one-hot encoded Pokémon types. The final 70 inputs included battle stats, type matchups, size, generation and engineered features.
- **Class imbalance** — We used PyTorch’s `BCEWithLogitsLoss` with a positive weight of 10.41 on the training split, reflecting 510 ordinary and 49 legendary examples.
- **Leakage audit** — A rule based on egg steps alone identified 63 of 70 legendaries with two false alarms. I tested adding egg steps, capture rate, base happiness, experience growth and genderless status. Model B’s mean CV F1 rose from **0.5789 to 0.8818**. We excluded these fields because they may encode design decisions tied to legendary status.

<details>
<summary>Explore the team’s architecture and optimizer experiments</summary>

The architecture sweep compared 27 combinations of depth, width and activation. The solver sweep compared 27 combinations of optimizer, learning rate and batch size.

![Validation accuracy and F1 for different network depths, widths and activations.](./assets/architecture-sweep.png)

![Validation loss by training time for three optimizers and by epoch for different batch sizes.](./assets/optimizer-sweep.png)

</details>

## Error analysis and next steps

Four of Model B’s five missed legendaries at 0.50 came from generation 7. Cosmog scored 0.0010 despite its legendary label, while Metagross scored 0.9987 despite its ordinary label. Battle stats cannot fully capture story roles or how the dataset treats different forms.

For a future release, I would hold out an entire generation, compare recall and false alarms by generation, and review high-scoring errors alongside a sample of low-scoring cases. The [report](./BDA500_Group10_Legendary_Pokemon_Technical_Report.pdf) outlines checks for input quality, leakage and changes in the data.

## Run the notebook

From the project folder, install the [Python dependencies](./requirements.txt) and open JupyterLab.

```bash
python -m pip install -r requirements.txt
python -m jupyterlab BDA500_Project2_Group10_PokemonLegendary_NN.ipynb
```

Keep `pokemon.csv` beside the notebook. Select **Run All Cells** to train the models, run the experiments and regenerate the figures. The notebook sets seed 42, saves both best checkpoints under `checkpoints/` and overwrites `pokemon_predictions.csv`. Results can vary with library versions.
