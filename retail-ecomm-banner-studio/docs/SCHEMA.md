# Content Schema Reference

This document shows the exact field mapping for each supported CMS.

---

## Canonical Schema

The internal canonical payload (used as the base before CMS-specific transformation):

```json
{
  "bannerText":        "string  — generated banner copy",
  "productName":       "string  — product style name",
  "segment":           "string  — Women | Men | Kids | Active | Other",
  "category":          "string  — Denim | Tops | Outerwear | Bottoms | ...",
  "department":        "string  — raw department string from dataset",
  "recommendationTag": "string  — NLG template used",
  "campaignCategory":  "string  — TF-IDF keyword category",
  "nlpRelevanceScore": "number  — keyword match count",
  "sentimentScore":    "number  — lift-score sentiment integer",
  "hasCTA":            "boolean — presence of action word in banner",
  "wordCount":         "number  — banner word count",
  "engagementTier":    "string  — High | Mid | Low",
  "engagementScore":   "number  — composite (ctr×0.3 + cartRate×0.4 + cvr×0.3)",
  "conversionRate":    "number  — purchases / views",
  "clickThroughRate":  "number  — clicks / views",
  "addToCartRate":     "number  — add_to_cart / clicks",
  "totalViews":        "number  — total product page views",
  "totalPurchases":    "number  — total purchase count",
  "avgPrice":          "number  — average price across variants",
  "createdAt":         "string  — ISO 8601 timestamp"
}
```

---

## Amplience

```json
{
  "_meta": {
    "contentTypeUri": "https://your-store.com/schemas/ai-product-banner.json",
    "deliveryId": "retail-banner-0001"
  },
  "bannerText": "...",
  "productName": "...",
  "segment": "...",
  "category": "...",
  "recommendationTag": "...",
  "campaignCategory": "...",
  "nlpRelevanceScore": 3,
  "sentimentScore": 2,
  "hasCTA": true,
  "wordCount": 18,
  "engagementTier": "High",
  "conversionRate": 0.0436,
  "clickThroughRate": 0.1752,
  "addToCartRate": 0.4284,
  "totalViews": 223927,
  "totalPurchases": 10118,
  "avgPrice": 45.15,
  "department": "Womens Denim",
  "status": "draft",
  "createdAt": "2025-03-25T12:00:00.000Z"
}
```

---

## Contentful

Fields are wrapped in locale objects per the CMA spec:

```json
{
  "sys": {
    "contentType": { "sys": { "id": "aiProductBanner" } }
  },
  "fields": {
    "bannerText":        { "en-US": "..." },
    "productName":       { "en-US": "..." },
    "segment":           { "en-US": "Women" },
    "category":          { "en-US": "Denim" },
    "recommendationTag": { "en-US": "High Engagement" },
    "campaignCategory":  { "en-US": "denim" },
    "nlpRelevanceScore": { "en-US": 3 },
    "sentimentScore":    { "en-US": 2 },
    "hasCTA":            { "en-US": true },
    "wordCount":         { "en-US": 18 },
    "engagementTier":    { "en-US": "High" },
    "conversionRate":    { "en-US": 0.0436 },
    "clickThroughRate":  { "en-US": 0.1752 },
    "addToCartRate":     { "en-US": 0.4284 },
    "totalViews":        { "en-US": 223927 },
    "totalPurchases":    { "en-US": 10118 },
    "department":        { "en-US": "Womens Denim" }
  }
}
```

---

## Sanity

Uses the Mutations API `createOrReplace` operation:

```json
{
  "mutations": [{
    "createOrReplace": {
      "_id": "retail-banner-0001",
      "_type": "aiProductBanner",
      "bannerText": "...",
      "productName": "...",
      "segment": "Women",
      "category": "Denim",
      "recommendationTag": "High Engagement",
      "campaignCategory": "denim",
      "nlpRelevanceScore": 3,
      "sentimentScore": 2,
      "hasCTA": true,
      "wordCount": 18,
      "engagementTier": "High",
      "conversionRate": 0.0436,
      "clickThroughRate": 0.1752,
      "addToCartRate": 0.4284,
      "totalViews": 223927,
      "totalPurchases": 10118,
      "department": "Womens Denim",
      "_createdAt": "2025-03-25T12:00:00.000Z"
    }
  }]
}
```

---

## Storyblok

```json
{
  "story": {
    "name": "High-Rise Rock Brushb",
    "slug": "retail-banner-0001",
    "content": {
      "component": "ai_product_banner",
      "banner_text": "...",
      "product_name": "...",
      "segment": "Women",
      "category": "Denim",
      "recommendation_tag": "High Engagement",
      "campaign_category": "denim",
      "nlp_relevance_score": 3,
      "sentiment_score": 2,
      "has_cta": true,
      "engagement_tier": "High",
      "conversion_rate": 0.0436,
      "ctr": 0.1752,
      "cart_rate": 0.4284,
      "views": 223927,
      "purchases": 10118,
      "department": "Womens Denim"
    }
  },
  "publish": 0
}
```

---

## Prismic

```json
{
  "uid": "retail-banner-0001",
  "type": "ai_product_banner",
  "lang": "en-us",
  "data": {
    "banner_text": [{ "type": "paragraph", "text": "...", "spans": [] }],
    "product_name": "...",
    "segment": "Women",
    "category": "Denim",
    "recommendation_tag": "High Engagement",
    "campaign_category": "denim",
    "nlp_relevance_score": 3,
    "sentiment_score": 2,
    "has_cta": true,
    "word_count": 18,
    "engagement_tier": "High",
    "conversion_rate": 0.0436,
    "ctr": 0.1752,
    "cart_rate": 0.4284,
    "views": 223927,
    "purchases": 10118,
    "department": "Womens Denim"
  }
}
```

---

## DatoCMS

```json
{
  "data": {
    "type": "item",
    "attributes": {
      "banner_text": "...",
      "product_name": "...",
      "segment": "Women",
      "category": "Denim",
      "recommendation_tag": "High Engagement",
      "campaign_category": "denim",
      "nlp_relevance_score": "3",
      "sentiment_score": "2",
      "has_cta": true,
      "word_count": "18",
      "engagement_tier": "High",
      "conversion_rate": "0.0436",
      "ctr": "0.1752",
      "cart_rate": "0.4284",
      "total_views": "223927",
      "total_purchases": "10118",
      "department": "Womens Denim"
    },
    "relationships": {
      "item_type": { "data": { "type": "item_type", "id": "YOUR_ITEM_TYPE_ID" } }
    }
  }
}
```

---

## Content ID Convention

All content IDs follow the pattern: `retail-banner-{zero-padded-index}`

| Index | Content ID |
|-------|-----------|
| 1 | `retail-banner-0001` |
| 23 | `retail-banner-0023` |

For custom REST and Sanity, this is the document `_id`. For Amplience it is the `deliveryId`. For Storyblok it is the story `slug`. For Contentful and DatoCMS, the ID is assigned by the CMS on creation and returned in the response.
