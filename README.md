# Extension Factory

End-to-end Chrome extension creation and publishing pipeline. Invents, builds,
and publishes a sellable Chrome extension automatically.

## What it does

For each run:

1. **Invents** a new extension idea from the curated list (not yet created)
2. **Generates** the full extension code (manifest, background, popup, onboarding)
3. **Creates** icons (via Pollinations AI, with fallback) and promo images
4. **Takes** real popup screenshots via Playwright
5. **Publishes** landing page + privacy policy to GitHub Pages
6. **Builds** the extension ZIP
7. **Uploads** to Chrome Web Store as draft
8. **Creates** a LemonSqueezy product at €1.49 one-time
9. **Fills** the CWS listing and privacy fields automatically
10. Leaves the extension as draft — you review & publish manually

## Setup

### One-time

1. Install dependencies:
   ```
   pip install selenium playwright Pillow numpy
   python -m playwright install chromium
   ```

2. Have GitHub CLI (`gh`) installed and authenticated.

3. Have CWS OAuth tokens in `C:\Apps\Extensões\.cws_tokens.json`.

### Each run

1. **Close Chrome completely**, then relaunch with:
   ```
   "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir=C:\Apps\Extensoes\_debug_profile
   ```

2. **Log in** to:
   - Chrome Web Store developer console (google.com)
   - LemonSqueezy (app.lemonsqueezy.com) — optional but recommended

3. Run:
   ```
   python C:\Apps\ExtensionFactory\run.py
   ```

## Commands

```
python run.py             # Create a random unused extension
python run.py <slug>      # Create a specific idea
python run.py --list      # List all available ideas with [NEW]/[USED] status
```

## Structure

- `ideas.py` — Curated list of ~10 unused sellable ideas
- `code_generator.py` — Generates manifest, background, popup, onboarding from templates
- `asset_generator.py` — Generates icons (Pollinations AI / Pillow fallback) and promos
- `screenshot_taker.py` — Playwright popup screenshots + pro mockup
- `publisher.py` — CWS upload, LemonSqueezy product creation, CWS form filling
- `run.py` — Main orchestrator

## Adding new ideas

Edit `ideas.py` and append to the `IDEAS` list with required fields:
```python
{
    "slug": "my-new-ext",
    "name": "My Extension",
    "cws_name": "My Extension",
    "tagline": "Short snappy tagline",
    "category": "Produtividade",
    "permissions": ["storage", "activeTab"],
    "host_permissions": ["https://api.lemonsqueezy.com/*"],
    "free_features": ["Feature 1", "Feature 2", "Feature 3"],
    "pro_features": ["Pro feature 1", "Pro feature 2"],
    "color_primary": "#HEX",
    "color_secondary": "#HEX",
    "short_desc": "Description under 132 chars",
    "icon_concept": "Visual description for AI icon generation",
}
```

## Known limitations

- Idea generation uses a curated list (not real AI-invented). To make it truly
  creative, hook into Claude API in `ideas.py`.
- LemonSqueezy product creation requires browser login + CDP.
- Icon generation via Pollinations AI is free but inconsistent — fallback is a
  simple gradient + letter icon.
- CWS publish is not automated (API requires review anyway). Leaves drafts.
- Screenshots: the popup has placeholder content since the extension doesn't
  have real data. Taking a screenshot just shows the Pro-upgrade UI.

## Cost

- Free to run (Pollinations AI, GitHub Pages, Chrome Web Store free).
- CWS developer account one-time fee: $5 (already paid).
- LemonSqueezy takes ~5% of each sale.
