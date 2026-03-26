# NLP & Regression Pipeline

This document describes the machine learning and NLP methodology used in both the Jupyter notebook and the browser app.

---

## CRISP-DM Framework

The notebook follows the CRISP-DM (Cross-Industry Standard Process for Data Mining) framework across 6 phases:

| Phase | Description |
|-------|-------------|
| 1. Business Understanding | Define objectives: predict engagement, generate banners, align to campaigns |
| 2. Data Understanding | EDA on 2,000 product records — price distribution, null analysis, correlation |
| 3. Data Preparation | Feature engineering, label encoding, train/test split |
| 4. Modeling | Linear, Multiple, Ridge, Lasso, Logistic Regression |
| 5. NLP & Banner Generation | Keyword extraction, sentiment scoring, NLG template pipeline |
| 6. Evaluation | AI vs human banner comparison, quantitative metrics |

---

## Dataset

**Primary:** `product_engagement_data.xlsx` — 2,000 records, 14 columns

| Column | Type | Description |
|--------|------|-------------|
| BMC | string | Brand/Market/Channel code |
| style_id | int | Product style identifier |
| cc_id | int | Colour/variant identifier |
| price | float | Retail price |
| style | string | Product name/style |
| department | string | Department classification |
| avr_rating | float | Average star rating (89% null) |
| rating_count | float | Number of ratings |
| review_count | float | Number of reviews |
| views | int | Product page views |
| clicks | int | Click count |
| add_to_cart | int | Add-to-cart count |
| purchases | int | Conversion count |
| conversion_rate | float | purchases / views |

---

## Feature Engineering

```python
df['log_price']   = np.log1p(df['price'])
df['ctr']         = df['clicks'] / df['views']
df['cart_rate']   = df['add_to_cart'] / df['clicks']
df['dept_enc']    = LabelEncoder().fit_transform(df['department'])
df['bmc_enc']     = LabelEncoder().fit_transform(df['BMC'])
df['engagement_tier'] = pd.qcut(df['conversion_rate'], q=3, labels=['Low','Mid','High'])
```

**Feature set:** `['log_price', 'dept_enc', 'bmc_enc', 'ctr', 'cart_rate']`  
**Target (regression):** `conversion_rate`  
**Target (classification):** `high_engagement` (binary — above/below median conversion rate)

---

## Regression Models

All models trained on 80/20 train/test split with `StandardScaler` normalisation.

| Model | R² Score | Notes |
|-------|----------|-------|
| Linear Regression | 0.71 | Baseline |
| Ridge (α=1.0) | 0.71 | L2 regularisation |
| Lasso (α=0.001) | 0.71 | L1 regularisation |
| Logistic Regression | 86.5% accuracy | Binary high/low classification |

**Key coefficients (Ridge):**

| Feature | Coefficient | Interpretation |
|---------|------------|----------------|
| ctr | 0.0154 | Strongest positive predictor |
| cart_rate | 0.011 | Second strongest |
| bmc_enc | 0.0003 | Brand/channel has minor effect |
| dept_enc | 0.0001 | Department has minor effect |
| log_price | ~0.0 | Price has negligible direct effect |

---

## NLP Pipeline

### Strategy A — TF-IDF per Category

Products are bucketed into categories using seed terms, then TF-IDF is applied across each bucket's aggregated style names to surface the most distinctive terms per category.

```python
tfidf = TfidfVectorizer(min_df=1, max_features=300, sublinear_tf=True)
cat_matrix = tfidf.fit_transform([bucket_docs[c] for c in cats])
# Top 12 terms per category by TF-IDF score
```

### Strategy B — Co-occurrence Windowing

For each product in a category, tokens that appear within ±2 positions of seed terms are counted. High co-occurrence tokens are merged into the category keyword set.

```python
WINDOW = 2
for i, tok in enumerate(tokens):
    if any(s in tok for s in SEED_CATEGORIES[cat]):
        neighbors = tokens[max(0,i-WINDOW):i] + tokens[i+1:i+WINDOW+1]
        cooccur[cat].update(neighbors)
```

### Strategy C — Frequency Ranking

Raw term frequency per category bucket surfaces the highest-volume defining words, complementing the TF-IDF distinctiveness score.

### Derived Category Keywords

```
denim:     rock, brushb, strght, rockstar, flare, aline, velv, mini, jegging ...
basics:    girlfriend, fur, slide, easy, solid, novelty, hat, original ...
outerwear: gsprint, hood, core, mesh, jogger, short, long, tank ...
intimates: pant, poplin, knit, printed, flannel, fav, tshirt, sleep ...
kidswear:  ptf, garter, flc, val, aug, swtr, mock, popover ...
```

---

## Sentiment Lexicon — Lift Score Method

Instead of hardcoded word lists, positive and negative words are derived from the data using lift scoring:

```
lift(token) = P(token | high-engagement styles) / P(token | low-engagement styles)
```

- **Positive words** (lift > 1.15): tokens that appear disproportionately in high-converting styles
- **Negative words** (lift < 0.88): tokens that appear disproportionately in low-converting styles

**Derived positive words:** `fav, core, black, plaid, trainer, standard, cozy, ankle, crew, fashion, wool, woven, seasonal, jogger ...`  
**Derived negative words:** `belt, cable, scarf, relaxed, holiday, raglan, camo, graphic ...`

---

## NLG Banner Generation

Template-based Natural Language Generation with engagement data slot-filling:

```
{product}   → product style name
{cvr}       → conversion_rate × 100 (e.g. "4.4%")
{ctr}       → ctr × 100 (e.g. "17.5%")
{cart}      → cart_rate × 100 (e.g. "43%")
{views}     → views formatted with commas
{purchases} → purchases formatted with commas
{price}     → avg price formatted to 2dp
{cat}       → category (lowercase)
{occ}       → occasion / category context
```

**Template selection:** The NLG template is chosen based on the product's `engagement_tier` and `recommendationTag`. High-engagement products with conversion rate > 4.5% get the `Top Performer` template; others are matched to their recommendation tag.

---

## Keyword Relevance Scoring

Each product is assigned a campaign category based on keyword overlap:

```python
def keyword_relevance(text):
    text = text.lower()
    scores = {cat: sum(1 for kw in kws if kw in text)
              for cat, kws in CAMPAIGN_KEYWORDS.items()}
    return max(scores, key=scores.get), max(scores.values())
```

This drives both the NLP analysis panel in the UI and the `campaignCategory` field pushed to the CMS.
