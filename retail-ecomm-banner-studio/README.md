### Retail eComm Banner Generator Studio

**Author:** Uma

#### Executive summary

This project builds an AI-powered marketing banner generation system for retail e-commerce, using a CRISP-DM machine learning pipeline trained on 2,000 product engagement records. NLP keyword lexicons and sentiment scores are derived directly from the data using TF-IDF, co-occurrence windowing, and lift scoring against conversion rate  replacing all hardcoded word lists. Generated banners are slot-filled with real engagement metrics (conversion rate, CTR, add-to-cart %) and published to headless CMS platforms (Amplience, Contentful, Sanity, Storyblok, Prismic, DatoCMS) via live API calls. Ridge Regression achieves R² = 0.71 predicting conversion rate; Logistic Regression classifies high vs low engagement products at 86.5% accuracy.

#### Rationale

Marketing teams write product banner copy manually at scale without referencing the engagement signals already embedded in their product data. Conversion rate, CTR, and add-to-cart rate indicate what language and positioning resonates with shoppers, yet this data is rarely used to inform copy. This project asks whether automating banner generation from engagement data can produce more relevant, targeted, and scalable copy than manually written alternatives — and whether that copy can be pushed directly into a CMS publishing workflow without human re-entry.

#### Research Question

Can product engagement data (views, clicks, add-to-cart, purchases, conversion rate) be used to derive NLP keyword patterns and sentiment lexicons that improve AI-generated marketing banner copy — and can those banners be automatically published to a headless CMS with minimal human intervention?

#### Data Sources

| File | Records | Key Columns |
|------|---------|-------------|
| `product_engagement_data.xlsx` | 2,000 | BMC, price, style, department, views, clicks, add_to_cart, purchases, conversion_rate |
| `product_data.xlsx` | 2,000 | BMC, price, style, department, avr_rating, rating_count, review_count |
| `gap_campaigns_and_products_2015_2025.csv` | 37 | Record Type, Name, Season/Year, Theme, Target Categories |
| `gap_product_recommendations.csv` | 23 | Segment, Category, Product Name, Fit/Style, Occasion, Recommendation Tag |

The engagement dataset is the primary modelling source — all 2,000 records have fully populated engagement metrics. 89% of products have no star rating, making `conversion_rate` the only reliable target variable. Average conversion rate is 3.75%; average CTR is 17.4% across 387 unique styles and 59 departments.

#### Methodology

The project follows the CRISP-DM framework across six phases:

**Data Understanding** — EDA on price distribution, null analysis, department volume, and correlation between engagement features (CTR, cart rate, conversion rate, price).

**Data Preparation** — Feature engineering: `log_price = log1p(price)`, `ctr = clicks / views`, `cart_rate = add_to_cart / clicks`; label encoding of `department` and `BMC`; engagement tier classification via `pd.qcut(conversion_rate, q=3)`.

**Modeling** — Five models trained on an 80/20 train-test split with StandardScaler normalisation:
- Linear Regression, Multiple Regression, Ridge (α=1.0), Lasso (α=0.001) — all predicting `conversion_rate`
- Logistic Regression — classifying high vs low engagement (above/below median conversion rate)

**NLP Pipeline** — Three complementary data-driven techniques replace all hardcoded word lists:
- TF-IDF per category bucket to surface distinctive product name terms
- Co-occurrence windowing (±2 tokens) to find terms clustering around seed keywords
- Lift scoring — `P(token | high-converting) / P(token | low-converting)` — derives sentiment lexicons from engagement data rather than manually curated lists

**NLG** — Template-based banner generation with engagement metric slot-filling: `{cvr}%`, `{ctr}%`, `{cart}%`, `{views}`, `{purchases}`. Templates auto-selected by engagement tier (High / Mid / Low) and recommendation tag.

**CMS Integration** — Real `fetch()` API calls to 7 headless CMS platforms. Each adapter implements `buildPayload()`, `push()`, `publish()`, and `testConnection()` with the appropriate auth method (OAuth2 for Amplience, Bearer tokens for others). Every payload includes full engagement fields alongside the generated banner text.

#### Results

| Model | Target | Score |
|-------|--------|-------|
| Ridge Regression | R² on conversion_rate | **0.7144** |
| Logistic Regression | Accuracy — high/low engagement | **86.5%** |

CTR (coef: 0.0154) and add-to-cart rate (coef: 0.011) are the strongest conversion predictors; price has near-zero direct effect (coef: ~0.0). These results represent a significant improvement over the original notebook, which used only 216 rated products and achieved R² = 0.26 and 68.2% logistic accuracy.

NLP lift scoring identified `core`, `cozy`, `ankle`, `trainer`, `woven`, `seasonal` as high-engagement tokens and `belt`, `camo`, `raglan`, `holiday`, `scarf` as low-engagement tokens. The banner studio generates copy such as: *"Discover High-Rise Rock Brushb. With 223,927 views and 43% add-to-cart rate — this denim is proving itself. Shop now."* — slotting real engagement numbers into brand-appropriate copy.

#### Next steps

1. **A/B test AI vs human banners** on live CTR data to quantify whether engagement-data-informed copy outperforms manually written alternatives
2. **Collect star rating data** for the 89% of unrated products — the single highest-impact data quality improvement available to the model
3. **Fine-tune a generative model** (GPT or T5) on historical campaign copy to replace template-based NLG with production-quality copy that captures brand voice
4. **Deploy the FastAPI microservice** (`api/main.py`) as a REST endpoint accepting a product SKU and returning a CMS-ready banner payload on demand — bridging the ML pipeline and the CMS without re-running the notebook
5. **Webhook automation** — trigger banner generation and CMS push automatically when new products are added to the catalog
6. **Multi-language support** — extend the NLG pipeline to generate banners across locales using Contentful's locale system or Prismic's language routing

#### Outline of project

- [NLP Banner Generation Notebook](notebook/generate_marketing_banner_capstone_nlp.ipynb)
- [Banner Studio App](app/retail_ecomm_banner_studio.html)
- [FastAPI Microservice](api/main.py)
- [CMS Integration Guide](docs/CMS_INTEGRATION.md)
- [NLP & Regression Methodology](docs/NLP_PIPELINE.md)
- [Content Schema Reference](docs/SCHEMA.md)


##### Contact and Further Information

For questions about the NLP pipeline, CMS adapter implementation, or model results, please contact the author
