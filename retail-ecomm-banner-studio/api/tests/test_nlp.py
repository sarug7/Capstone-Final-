"""
Test suite for the Retail eComm Banner Generator API.
Run: pytest api/tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# ── Fixture ──────────────────────────────────────────────────────────────────

SAMPLE_PRODUCT = {
    "product_name": "High-Rise Rock Brushb",
    "segment": "Women",
    "category": "Denim",
    "department": "Womens Denim",
    "occasion": "Everyday / Casual",
    "price": 45.15,
    "views": 223927,
    "clicks": 39239,
    "purchases": 10118,
    "add_to_cart": 9567,
    "conversion_rate": 0.0436,
    "engagement_tier": "High",
}

LOW_ENGAGEMENT_PRODUCT = {
    "product_name": "Cable Scarf",
    "segment": "Women",
    "category": "Accessories",
    "department": "Womens Accessories",
    "occasion": "Winter",
    "price": 19.99,
    "views": 1200,
    "clicks": 60,
    "purchases": 8,
    "add_to_cart": 20,
    "conversion_rate": 0.0067,
    "engagement_tier": "Low",
}


# ── Health & config ───────────────────────────────────────────────────────────

def test_root():
    res = client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_templates():
    res = client.get("/templates")
    assert res.status_code == 200
    templates = res.json()["templates"]
    assert "Top Performer" in templates
    assert "Core Bestseller" in templates
    assert len(templates) >= 9


# ── NLP analysis ─────────────────────────────────────────────────────────────

def test_analyse_returns_expected_fields():
    res = client.post("/analyse", json=SAMPLE_PRODUCT)
    assert res.status_code == 200
    data = res.json()
    assert "sentiment_score" in data
    assert "sentiment_label" in data
    assert "top_category" in data
    assert "relevance_score" in data
    assert "category_scores" in data
    assert "matched_keywords" in data


def test_analyse_denim_category():
    res = client.post("/analyse", json=SAMPLE_PRODUCT)
    data = res.json()
    assert data["top_category"] == "denim"
    assert data["relevance_score"] >= 1


def test_analyse_sentiment_labels():
    res = client.post("/analyse", json=SAMPLE_PRODUCT)
    data = res.json()
    assert data["sentiment_label"] in ["Positive", "Neutral+", "Neutral", "Negative"]


# ── Banner generation ─────────────────────────────────────────────────────────

def test_generate_returns_banner():
    res = client.post("/generate", json=SAMPLE_PRODUCT)
    assert res.status_code == 200
    data = res.json()
    assert "banner_text" in data
    assert len(data["banner_text"]) > 10
    assert "word_count" in data
    assert data["word_count"] > 0
    assert "has_cta" in data
    assert "template_used" in data


def test_generate_high_engagement_template():
    res = client.post("/generate", json=SAMPLE_PRODUCT)
    data = res.json()
    assert data["template_used"] in ["Top Performer", "High Engagement"]


def test_generate_low_engagement_template():
    res = client.post("/generate", json=LOW_ENGAGEMENT_PRODUCT)
    data = res.json()
    assert data["template_used"] in ["Core Bestseller", "Value Pick", "Popular", "Core Classic"]


def test_generate_explicit_template():
    payload = {**SAMPLE_PRODUCT, "template": "Seasonal Pick"}
    res = client.post("/generate", json=payload)
    data = res.json()
    assert data["template_used"] == "Seasonal Pick"


def test_generate_cta_detection():
    res = client.post("/generate", json=SAMPLE_PRODUCT)
    data = res.json()
    if "shop" in data["banner_text"].lower() or "discover" in data["banner_text"].lower():
        assert data["has_cta"] is True


def test_generate_banner_contains_product_name():
    res = client.post("/generate", json=SAMPLE_PRODUCT)
    data = res.json()
    assert "High-Rise Rock Brushb" in data["banner_text"]


# ── CMS payload ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("cms", ["amplience", "contentful", "sanity", "storyblok", "prismic", "datocms", "custom"])
def test_payload_all_cms(cms):
    res = client.post(f"/payload/{cms}", json=SAMPLE_PRODUCT)
    assert res.status_code == 200
    data = res.json()
    assert data["cms"] == cms
    assert "banner_text" in data
    assert "campaign_category" in data
    assert "engagement_tier" in data
    assert data["engagement_tier"] == "High"
    assert data["conversion_rate"] == pytest.approx(0.0436, rel=1e-3)


def test_payload_unsupported_cms():
    res = client.post("/payload/wordpress", json=SAMPLE_PRODUCT)
    assert res.status_code == 400
    assert "Unsupported CMS" in res.json()["detail"]


def test_payload_includes_engagement_fields():
    res = client.post("/payload/contentful", json=SAMPLE_PRODUCT)
    data = res.json()
    assert data["total_views"] == 223927
    assert data["total_purchases"] == 10118
    assert data["avg_price"] == pytest.approx(45.15, rel=1e-3)
    assert "click_through_rate" in data
    assert "add_to_cart_rate" in data


# ── Batch endpoint ────────────────────────────────────────────────────────────

def test_batch_payload():
    products = [SAMPLE_PRODUCT, LOW_ENGAGEMENT_PRODUCT]
    res = client.post("/payload/contentful/batch", json=products)
    assert res.status_code == 200
    results = res.json()
    assert len(results) == 2
    assert results[0]["product_name"] == "High-Rise Rock Brushb"
    assert results[1]["product_name"] == "Cable Scarf"


def test_batch_limit():
    products = [SAMPLE_PRODUCT] * 101
    res = client.post("/payload/contentful/batch", json=products)
    assert res.status_code == 400
    assert "100" in res.json()["detail"]


# ── NLP smoke test (importable standalone) ───────────────────────────────────

def test_nlp_pipeline():
    """Standalone smoke test for the NLP functions — called directly by CI."""
    from main import (
        sentiment_score, sentiment_label, keyword_relevance,
        generate_banner_text, has_cta, tokenise,
    )

    # Sentiment
    assert sentiment_score("core classic cozy ankle") > 0
    assert sentiment_score("belt scarf camo raglan") < 0
    assert sentiment_score("plain product") <= 0

    # Labels
    assert sentiment_label(3) == "Positive"
    assert sentiment_label(1) == "Neutral+"
    assert sentiment_label(0) == "Neutral"
    assert sentiment_label(-1) == "Negative"

    # Keyword relevance
    rel = keyword_relevance("jeans denim slim straight")
    assert rel["topCategory"] == "denim"
    assert rel["relevanceScore"] >= 2

    rel2 = keyword_relevance("hoodie jogger core mesh")
    assert rel2["topCategory"] == "outerwear"

    # Banner generation
    banner = generate_banner_text(
        product_name="Test Product",
        template="Core Bestseller",
        cat="Denim",
        occ="casual",
        cvr=0.04,
        ctr=0.17,
        cart_rate=0.42,
        views=50000,
        purchases=2000,
        price=39.99,
    )
    assert "Test Product" in banner
    assert len(banner) > 10

    # CTA detection
    assert has_cta("Shop now for great deals") is True
    assert has_cta("A crowd favourite product") is False

    print("✓ All NLP smoke tests passed")


if __name__ == "__main__":
    test_nlp_pipeline()
    print("✓ Standalone NLP test passed")
