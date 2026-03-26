"""
Retail eComm Banner Generator — FastAPI Microservice

Wraps the NLP + NLG pipeline in a REST API.
Accepts a product payload and returns a generated banner
with NLP scores, formatted for any configured headless CMS.

Usage:
    uvicorn main:app --reload --port 8000
    # Docs at http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import re
from collections import Counter

app = FastAPI(
    title="Retail eComm Banner Generator API",
    description="NLP-driven marketing banner generation with headless CMS payload formatting.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── NLP DATA (derived from 2,000-record engagement dataset) ──────────────────

POS_WORDS = [
    "fav", "core", "black", "plaid", "trainer", "standard", "cozy", "ankle",
    "crew", "fashion", "wool", "woven", "seasonal", "jogger", "zip", "garter",
    "skin", "classic", "premium", "essential", "elevated", "quality", "iconic",
]

NEG_WORDS = [
    "belt", "cable", "scarf", "relaxed", "holiday", "raglan", "camo",
    "basic", "plain", "generic", "graphic",
]

KW_CATS = {
    "denim": [
        "rock", "brushb", "strght", "rockstar", "flare", "aline", "velv",
        "mini", "jegging", "jeans", "denim", "slim", "wide", "straight",
    ],
    "basics": [
        "girlfriend", "fur", "slide", "easy", "solid", "novelty", "hat",
        "original", "tee", "cotton", "crewneck", "shirt", "polo",
    ],
    "outerwear": [
        "gsprint", "hood", "core", "mesh", "jogger", "jacket", "hoodie",
        "puffer", "vest", "bomber", "fleece", "quilted",
    ],
    "intimates": [
        "pant", "poplin", "knit", "printed", "flannel", "fav", "tshirt",
        "sleep", "bra", "underwear",
    ],
    "kidswear": [
        "ptf", "garter", "flc", "val", "aug", "swtr", "mock", "popover",
        "toddler", "baby", "onesie",
    ],
}

TEMPLATES = {
    "Top Performer": "Our #1 {product} — {cvr}% conversion rate. Customers can't stop buying. Shop now.",
    "High Engagement": "Discover {product}. With {views} views and {cart}% add-to-cart rate — this {cat} is proving itself. Shop now.",
    "Trending": "The {product} is trending right now. {purchases} purchases and a {ctr}% click-through. Elevate your {occ} look today.",
    "Core Bestseller": "A proven favourite. {product} — {purchases} purchases and counting. Shop the {cat} essential.",
    "Value Pick": "Great value meets great style. The {product} — trusted by shoppers at ${price}.",
    "Seasonal Pick": "This season's must-have: {product}. Perfect for {occ}. Free shipping on $50+.",
    "Popular": "A crowd favourite. The {product} — built for everyday life.",
    "Top Rated": "Customer-loved {product}. Rated top in {cat}. Free shipping on $50+.",
    "Core Classic": "The {product}: built to last, made to move. Shop our essentials.",
}


# ── NLP FUNCTIONS ─────────────────────────────────────────────────────────────

STOP = {"the", "a", "an", "in", "of", "for", "and", "or", "with", "to", "by"}


def tokenise(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP]


def sentiment_score(text: str) -> int:
    text = text.lower()
    return sum(1 for w in POS_WORDS if w in text) - sum(1 for w in NEG_WORDS if w in text)


def sentiment_label(score: int) -> str:
    if score >= 2:
        return "Positive"
    if score == 1:
        return "Neutral+"
    if score == 0:
        return "Neutral"
    return "Negative"


def keyword_relevance(text: str) -> dict:
    text = text.lower()
    scores = {cat: sum(1 for kw in kws if kw in text) for cat, kws in KW_CATS.items()}
    top_cat = max(scores, key=scores.get)
    return {"topCategory": top_cat, "relevanceScore": scores[top_cat], "allScores": scores}


def has_cta(banner: str) -> bool:
    return bool(re.search(r"shop|discover|get|buy|explore", banner, re.I))


def generate_banner_text(product_name: str, template: str, cat: str, occ: str,
                          cvr: float, ctr: float, cart_rate: float,
                          views: int, purchases: int, price: float) -> str:
    tpl = TEMPLATES.get(template, TEMPLATES["Core Bestseller"])
    return (
        tpl
        .replace("{product}", product_name)
        .replace("{cat}", cat.lower())
        .replace("{occ}", occ.lower())
        .replace("{cvr}", f"{cvr * 100:.1f}")
        .replace("{ctr}", f"{ctr * 100:.1f}")
        .replace("{cart}", f"{cart_rate * 100:.0f}")
        .replace("{views}", f"{views:,}")
        .replace("{purchases}", f"{purchases:,}")
        .replace("{price}", f"{price:.2f}")
    )


# ── REQUEST / RESPONSE MODELS ─────────────────────────────────────────────────

class ProductInput(BaseModel):
    product_name: str = Field(..., example="High-Rise Rock Brushb")
    segment: str = Field(..., example="Women")
    category: str = Field(..., example="Denim")
    department: str = Field("", example="Womens Denim")
    occasion: str = Field("", example="Everyday / Casual")
    price: float = Field(0.0, example=45.15)
    views: int = Field(0, example=223927)
    clicks: int = Field(0, example=39239)
    purchases: int = Field(0, example=10118)
    add_to_cart: int = Field(0, example=9567)
    conversion_rate: float = Field(0.0, example=0.0436)
    engagement_tier: str = Field("Mid", example="High")
    template: Optional[str] = Field(None, example="High Engagement")


class NLPAnalysis(BaseModel):
    sentiment_score: int
    sentiment_label: str
    top_category: str
    relevance_score: int
    category_scores: dict
    matched_keywords: list[str]


class BannerResponse(BaseModel):
    banner_text: str
    template_used: str
    word_count: int
    has_cta: bool
    specificity: int
    nlp: NLPAnalysis


class CMSPayload(BaseModel):
    cms: str
    banner_text: str
    product_name: str
    segment: str
    category: str
    department: str
    recommendation_tag: str
    campaign_category: str
    nlp_relevance_score: int
    sentiment_score: int
    has_cta: bool
    word_count: int
    engagement_tier: str
    conversion_rate: float
    click_through_rate: float
    add_to_cart_rate: float
    total_views: int
    total_purchases: int
    avg_price: float


# ── ROUTES ────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {
        "service": "Retail eComm Banner Generator API",
        "version": "1.0.0",
        "status": "healthy",
        "endpoints": ["/generate", "/analyse", "/payload/{cms}", "/templates", "/health"],
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.get("/templates", tags=["Config"])
def list_templates():
    """Return all available NLG template names and their pattern."""
    return {"templates": TEMPLATES}


@app.post("/analyse", response_model=NLPAnalysis, tags=["NLP"])
def analyse(product: ProductInput):
    """Run NLP analysis on a product — sentiment, keyword category, relevance score."""
    text = f"{product.product_name} {product.category} {product.department}"
    rel = keyword_relevance(text)
    sent = sentiment_score(text)
    matched = [kw for kws in KW_CATS.values() for kw in kws if kw in text.lower()]
    return NLPAnalysis(
        sentiment_score=sent,
        sentiment_label=sentiment_label(sent),
        top_category=rel["topCategory"],
        relevance_score=rel["relevanceScore"],
        category_scores=rel["allScores"],
        matched_keywords=list(set(matched)),
    )


@app.post("/generate", response_model=BannerResponse, tags=["Banner"])
def generate(product: ProductInput):
    """
    Generate a marketing banner for a product using the NLP + NLG pipeline.
    Template auto-selected from engagement_tier if not specified.
    """
    # Auto-select template from engagement data
    tpl = product.template
    if not tpl:
        if product.engagement_tier == "High" and product.conversion_rate > 0.045:
            tpl = "Top Performer"
        elif product.engagement_tier == "High":
            tpl = "High Engagement"
        elif product.conversion_rate > 0.038:
            tpl = "Trending"
        else:
            tpl = "Core Bestseller"

    ctr = product.clicks / max(product.views, 1)
    cart_rate = product.add_to_cart / max(product.clicks, 1)

    banner = generate_banner_text(
        product_name=product.product_name,
        template=tpl,
        cat=product.category,
        occ=product.occasion or product.category,
        cvr=product.conversion_rate,
        ctr=ctr,
        cart_rate=cart_rate,
        views=product.views,
        purchases=product.purchases,
        price=product.price,
    )

    text = f"{product.product_name} {product.category} {product.department}"
    rel = keyword_relevance(text)
    sent = sentiment_score(text)
    matched = [kw for kws in KW_CATS.values() for kw in kws if kw in text.lower()]
    words = banner.split()

    return BannerResponse(
        banner_text=banner,
        template_used=tpl,
        word_count=len(words),
        has_cta=has_cta(banner),
        specificity=len([w for w in words if len(w) > 5]),
        nlp=NLPAnalysis(
            sentiment_score=sent,
            sentiment_label=sentiment_label(sent),
            top_category=rel["topCategory"],
            relevance_score=rel["relevanceScore"],
            category_scores=rel["allScores"],
            matched_keywords=list(set(matched)),
        ),
    )


@app.post("/payload/{cms}", response_model=CMSPayload, tags=["CMS"])
def build_payload(cms: str, product: ProductInput):
    """
    Generate a banner and return the full CMS-formatted payload.
    Supported cms values: amplience, contentful, sanity, storyblok, prismic, datocms, custom
    """
    supported = ["amplience", "contentful", "sanity", "storyblok", "prismic", "datocms", "custom"]
    if cms not in supported:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported CMS '{cms}'. Supported: {', '.join(supported)}",
        )

    # Generate banner
    banner_resp = generate(product)
    ctr = product.clicks / max(product.views, 1)
    cart_rate = product.add_to_cart / max(product.clicks, 1)

    return CMSPayload(
        cms=cms,
        banner_text=banner_resp.banner_text,
        product_name=product.product_name,
        segment=product.segment,
        category=product.category,
        department=product.department,
        recommendation_tag=banner_resp.template_used,
        campaign_category=banner_resp.nlp.top_category,
        nlp_relevance_score=banner_resp.nlp.relevance_score,
        sentiment_score=banner_resp.nlp.sentiment_score,
        has_cta=banner_resp.has_cta,
        word_count=banner_resp.word_count,
        engagement_tier=product.engagement_tier,
        conversion_rate=product.conversion_rate,
        click_through_rate=round(ctr, 4),
        add_to_cart_rate=round(cart_rate, 4),
        total_views=product.views,
        total_purchases=product.purchases,
        avg_price=product.price,
    )


@app.post("/payload/{cms}/batch", tags=["CMS"])
def build_payload_batch(cms: str, products: list[ProductInput]):
    """Generate banners and CMS payloads for a batch of products."""
    if len(products) > 100:
        raise HTTPException(status_code=400, detail="Batch size limited to 100 products.")
    return [build_payload(cms, p) for p in products]
