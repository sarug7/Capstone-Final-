# Contributing

## Getting Started

```bash
git clone https://github.com/YOUR_USERNAME/retail-ecomm-banner-studio.git
cd retail-ecomm-banner-studio

# Install Python dependencies
pip install -r requirements.txt
pip install -r api/requirements.txt

# Run the API locally
cd api && uvicorn main:app --reload
# Docs at http://localhost:8000/docs

# Open the app
open app/retail_ecomm_banner_studio.html
```

## Project Layout

| Path | Purpose |
|------|---------|
| `app/` | Single-file HTML/CSS/JS application |
| `api/` | FastAPI microservice — NLP + NLG + CMS payload builder |
| `api/tests/` | pytest test suite |
| `notebook/` | CRISP-DM Jupyter notebook |
| `data/` | Source datasets |
| `docs/` | CMS integration, NLP methodology, schema reference |
| `.github/` | CI/CD workflows, issue templates, PR template |

## Adding a New CMS Adapter

Each CMS adapter in `app/retail_ecomm_banner_studio.html` is a self-contained object inside `CMS_ADAPTERS`. To add a new one:

### 1. Add the adapter object

```js
myplatform: {
  id: 'myplatform',
  label: 'My Platform',
  abbr: 'MP',
  color: '#hex',
  lightColor: '#lighter-hex',
  contentTypeLabel: 'API description',
  apiBase: 'https://api.myplatform.com',
  docsUrl: 'https://docs.myplatform.com',
  defaultConfig: { apiKey: '', spaceId: '', contentTypeId: '' },
  configFields: [
    { key: 'apiKey', label: 'API Key', placeholder: '...', type: 'password', hint: 'Where to find it' },
    { key: 'spaceId', label: 'Space ID', placeholder: '...', hint: 'Where to find it' },
  ],
  buildPayload(p, banner, nlp) {
    return {
      // CMS-specific format
      bannerText: banner,
      ...engagementFields(p),  // always include engagement data
    };
  },
  buildSchemaFields(p, banner, nlp) {
    return [
      { key: 'field.name', val: banner || '—', hi: true },
      // ...
    ];
  },
  async push(payload) {
    if (!this.cfg.apiKey) throw new Error('API Key is required');
    const url = `${this.apiBase}/content`;
    const data = await cmsReq('POST', url, { Authorization: `Bearer ${this.cfg.apiKey}` }, payload, this.label);
    return { id: data.id, status: 'draft', url: `https://app.myplatform.com/content/${data.id}` };
  },
  async publish(contentId) {
    const url = `${this.apiBase}/content/${contentId}/publish`;
    await cmsReq('PUT', url, { Authorization: `Bearer ${this.cfg.apiKey}` }, null, this.label);
    return { id: contentId, status: 'published' };
  },
  async testConnection() {
    if (!this.cfg.apiKey) return { ok: false, msg: 'API Key is required.' };
    try {
      await cmsReq('GET', `${this.apiBase}/me`, { Authorization: `Bearer ${this.cfg.apiKey}` }, null, this.label);
      return { ok: true, msg: `✓ Connected to My Platform` };
    } catch(e) { return { ok: false, msg: e.message }; }
  },
},
```

### 2. Add the FastAPI route handler

In `api/main.py`, the `/payload/{cms}` route handles all CMS types through the canonical payload. Add a mapping entry if your CMS needs a custom field transformation.

### 3. Add documentation

- Add a section to `docs/CMS_INTEGRATION.md` with field descriptions and hints
- Add the payload schema to `docs/SCHEMA.md`

### 4. Add tests

```python
# In api/tests/test_nlp.py
@pytest.mark.parametrize("cms", [..., "myplatform"])
def test_payload_all_cms(cms):
    ...
```

### 5. Submit a PR

Use the PR template and check all items in the CMS adapter checklist.

## Code Style

- **JavaScript:** no frameworks, ES6+, async/await, no trailing `delay()` mocks
- **Python:** PEP8, `black` formatting, type hints on all function signatures
- **Docs:** sentence case, tables for field references, code blocks for all examples

## Running Tests

```bash
# JS syntax check
node -e "
  const fs = require('fs');
  const html = fs.readFileSync('app/retail_ecomm_banner_studio.html', 'utf8');
  const script = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/)[1];
  new Function(script);
  console.log('✓ JS syntax valid');
"

# Python tests
pip install -r api/requirements.txt
pytest api/tests/ -v

# NLP smoke test standalone
python api/tests/test_nlp.py
```
