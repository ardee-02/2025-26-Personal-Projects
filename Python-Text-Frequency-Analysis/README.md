# Text Analytics in Python | Word and Bigram Frequencies

**Four of the ten most frequent word pairs came entirely from illustration notes.** In Charles Dickens’s *A Christmas Carol*, “original manuscript” ranked sixth with 71 occurrences. Removing 81 bracketed notes reduced that count to zero. “Said Scrooge” held steady at 96.

[Open the notebook](./FinalProject_Rishi.ipynb) · [Inspect the source text](./a_christmas_carol.txt) · [View the chart](./assets/top-bigrams.svg)

![The ten most frequent word pairs. Pairs ranked sixth through ninth occur only in illustration notes.](./assets/top-bigrams.svg)

## From raw text to ranked results

I built a Python program that converts unstructured text into two frequency tables. It reports the **20 most common words** and **10 most common bigrams** (pairs of consecutive words).

- **Text preprocessing** — Lowercase the text, replace punctuation and digits with spaces, then split it into 29,592 tokens.
- **Hash tables** — Count 4,260 distinct tokens using strings as dictionary keys and 18,800 distinct bigrams using tuple keys.
- **Ranking** — Reuse one sorting function to return the most frequent entries from either dictionary.

The tokenizer splits contractions and allows pairs across sentence boundaries. For example, `Scrooge’s` becomes `scrooge` and `s`.

## Why the source matters

The supplied filename referred to *Huckleberry Finn*, but the text opens with “Marley’s Ghost.” The file here uses the correct title and retains the notes so the original results are reproducible.

The same issue can affect customer feedback analysis. A repeated email footer could outrank a common complaint. Comparing rankings before and after removing boilerplate helps an analyst check which phrases customers actually wrote.

## Reproduce the analysis

Keep the notebook and text file together. Open the notebook in Jupyter or VS Code, choose a Python 3 kernel and select **Run All**. The analysis requires no third-party Python packages.

<details>
<summary>Check the effect of illustration notes</summary>

Run this additional cell after the notebook. The pattern targets this edition’s bracketed notes.

```python
import re

text = read_text("adventures_of_huckleberry_finn.txt")
cleaned, removed = re.subn(r"\[[^\]]*\]", " ", text)
print("Notes removed", removed)

for label, sample in [("Full text", text), ("Without notes", cleaned)]:
    words = preprocess(sample)
    pairs = count_bigrams(identify_bigram(words))
    assert sum(pairs.values()) == len(words) - 1
    print(label, len(words), "tokens")
    display_func_bigram(get_top(pairs, n=10))
```

The filtered text contains **29,165 tokens**. The top five pairs keep their original ranks and counts.

</details>

**Rishi Raj Das** · Seneca Polytechnic
