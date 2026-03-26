# CMS Integration Guide

Each headless CMS requires different credentials and has its own content schema mapping. This guide covers field-by-field setup for all 7 supported adapters.

---

## Amplience

**API:** Dynamic Content Management API v2  
**Docs:** https://amplience.com/developers/docs/api/

| Field | Where to find it |
|-------|-----------------|
| Hub ID | Amplience Dashboard → Settings → Hub Details → Hub ID |
| OAuth Client ID | Settings → API Keys → your key → Client ID |
| OAuth Client Secret | Settings → API Keys → your key → Client Secret |
| Content Type URI | The full URI of your `ai-product-banner` content type registered in the hub |

**Authentication:** OAuth2 `client_credentials` grant — the app exchanges your Client ID and Secret for a Bearer token at `https://auth.adis.ws/oauth/token` before each request.

**Push endpoint:** `POST /v2/content/hubs/{hubId}/content-items`  
**Publish endpoint:** `PUT /v2/content/content-items/{id}/publish`

**Content type setup:** Register a content type in your hub with the URI matching your configured value. Minimum required fields: `bannerText` (string), `productName` (string), `status` (string).

---

## Contentful

**API:** Content Management API v1  
**Docs:** https://www.contentful.com/developers/docs/references/content-management-api/

| Field | Where to find it |
|-------|-----------------|
| Space ID | Contentful web app → Settings → Space → Space ID |
| Environment ID | Usually `master` — check Settings → Environments |
| Management API Token | Settings → API Keys → Content Management Tokens → Generate token |
| Content Type ID | Settings → Content model → your banner type → API identifier |
| Locale | Your space's default locale, e.g. `en-US` |

**Push endpoint:** `POST /spaces/{spaceId}/environments/{env}/entries`  
**Publish endpoint:** `PUT /entries/{id}/published`

**Content type setup:** Create a content type in Contentful with these fields (all Short text unless noted):
`bannerText`, `productName`, `segment`, `category`, `recommendationTag`, `campaignCategory`, `engagementTier`, `conversionRate` (Number), `clickThroughRate` (Number), `hasCTA` (Boolean).

---

## Sanity

**API:** Content Lake Mutations API  
**Docs:** https://www.sanity.io/docs/http-api

| Field | Where to find it |
|-------|-----------------|
| Project ID | sanity.io/manage → select project → Project ID in the header |
| Dataset | Usually `production` — visible in sanity.io/manage → Datasets |
| API Version | Date string, e.g. `2021-06-07` |
| Write Token | Manage → API → Tokens → Add API Token → choose Editor role |
| Schema Type | The `_type` name defined in your Sanity schema, e.g. `aiProductBanner` |

**Push endpoint:** `POST /v{apiVersion}/data/mutate/{dataset}` with `createOrReplace` mutation  
**Publish endpoint:** Same mutate endpoint with `patch.set.publishedAt`

**Schema setup:** Add a document type to your Sanity schema:
```js
export default {
  name: 'aiProductBanner',
  type: 'document',
  fields: [
    { name: 'bannerText', type: 'text' },
    { name: 'productName', type: 'string' },
    { name: 'segment', type: 'string' },
    { name: 'category', type: 'string' },
    { name: 'engagementTier', type: 'string' },
    { name: 'conversionRate', type: 'number' },
    { name: 'campaignCategory', type: 'string' },
    { name: 'hasCTA', type: 'boolean' },
  ]
}
```

---

## Storyblok

**API:** Management API v1  
**Docs:** https://www.storyblok.com/docs/api/management

| Field | Where to find it |
|-------|-----------------|
| Space ID | Storyblok Dashboard → Space Settings → Space ID |
| Management Token | Space → Settings → API Keys → Management Token |
| Component Name | Technical name (slug) of your banner component, e.g. `ai_product_banner` |
| Story Folder | Path where stories are created, e.g. `/banners/` |

**Push endpoint:** `POST /v1/spaces/{spaceId}/stories`  
**Publish endpoint:** `PUT /v1/spaces/{spaceId}/stories/{id}/publish`

**Component setup:** Create a component in Storyblok with these fields:
`banner_text` (Textarea), `product_name` (Text), `segment` (Text), `category` (Text), `campaign_category` (Text), `engagement_tier` (Text), `conversion_rate` (Number), `has_cta` (Boolean).

---

## Prismic

**API:** Migration API v2  
**Docs:** https://prismic.io/docs/migration-api

| Field | Where to find it |
|-------|-----------------|
| Repository Name | Your Prismic repo slug from the URL: `https://your-repo.prismic.io` |
| Write Token | Settings → API & Security → Generate a token with write access |
| Master Ref | Call `GET https://your-repo.cdn.prismic.io/api/v2` → find the ref where `isMasterRef: true` |
| Custom Type ID | The API ID of your banner Custom Type, e.g. `ai_product_banner` |

**Push endpoint:** `POST https://migration.prismic.io/documents`  
**Publish endpoint:** `PATCH https://migration.prismic.io/documents/{id}`

**Custom Type setup:** Create a Custom Type in the Prismic builder with fields:
`banner_text` (Rich Text), `product_name` (Key Text), `segment` (Key Text), `campaign_category` (Key Text), `engagement_tier` (Key Text), `conversion_rate` (Number), `has_cta` (Boolean).

---

## DatoCMS

**API:** Content Management API v3  
**Docs:** https://www.datocms.com/docs/content-management-api

| Field | Where to find it |
|-------|-----------------|
| Full-access API Token | Project Settings → API Tokens → Full-access token |
| Model API Key | Settings → Models → your banner model → API Key field |
| Item Type ID | Settings → Models → click your model → the numeric ID in the URL |

**Push endpoint:** `POST https://site-api.datocms.com/items`  
**Publish endpoint:** `PUT https://site-api.datocms.com/items/{id}/publish`

**Model setup:** Create a model in DatoCMS with these fields:
`banner_text` (Single-line string), `product_name` (Single-line), `segment` (Single-line), `category` (Single-line), `engagement_tier` (Single-line), `conversion_rate` (Float), `has_cta` (Boolean), `campaign_category` (Single-line).

---

## Custom REST

Use this adapter for any CMS with a REST API not listed above (e.g. Directus, Strapi, KeystoneJS, Hygraph, Agility CMS).

| Field | Description |
|-------|-------------|
| API Endpoint URL | Full URL for content creation, e.g. `https://your-cms.com/api/items` |
| HTTP Method | `POST` to create, `PUT` to upsert by ID |
| Authorization Header Value | Full value including type, e.g. `Bearer sk-xxxx` or `Token abc123` |
| Content Type ID | The type identifier sent in the payload body |
| Extra Headers (JSON) | Any additional headers as a JSON object, e.g. `{"X-Space-ID":"abc"}` |

The payload sent is a flat JSON object including all banner fields plus all engagement data fields. Adapt the endpoint and auth to match your CMS's ingestion format.

---

## Payload Fields Reference

All adapters send these fields (field names vary per CMS — see [`SCHEMA.md`](SCHEMA.md)):

| Field | Type | Source |
|-------|------|--------|
| bannerText | string | NLG pipeline |
| productName | string | Product data |
| segment | string | Product data |
| category | string | Product data |
| recommendationTag | string | NLP classification |
| campaignCategory | string | TF-IDF keyword matching |
| nlpRelevanceScore | number | Keyword match count |
| sentimentScore | number | Lift-score lexicon |
| hasCTA | boolean | Regex detection |
| wordCount | number | Banner text |
| engagementTier | string | Regression model |
| conversionRate | number | Engagement dataset |
| clickThroughRate | number | Engagement dataset |
| addToCartRate | number | Engagement dataset |
| totalViews | number | Engagement dataset |
| totalPurchases | number | Engagement dataset |
| avgPrice | number | Product data |
| department | string | Product data |
