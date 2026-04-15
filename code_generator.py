# -*- coding: utf-8 -*-
"""
Generate extension code (manifest.json, background.js, popup, onboarding).
Uses the same template/pattern as the existing 50 extensions.
"""
import os, json, re

EXT_BASE = r'C:\Apps\Extensões'

ADMIN_KEY_HASH = '2224efe8cf6ee8a7b531ef999eeb144a0a5c949d40835baac27825cf1614bdfd'


def license_prefix(slug):
    """Generate a 2-letter license prefix from the slug."""
    parts = slug.split('-')
    if len(parts) >= 2:
        return parts[0][0].lower() + parts[1][0].lower()
    return slug[:2].lower()


def generate_manifest(idea):
    """Generate manifest.json content."""
    return {
        "manifest_version": 3,
        "name": idea['name'],
        "version": "1.0.0",
        "description": idea['short_desc'][:132],
        "permissions": idea['permissions'],
        "host_permissions": idea['host_permissions'],
        "action": {
            "default_popup": "popup/popup.html",
            "default_icon": {
                "16": "icons/icon16.png",
                "48": "icons/icon48.png",
                "128": "icons/icon128.png"
            }
        },
        "icons": {
            "16": "icons/icon16.png",
            "48": "icons/icon48.png",
            "128": "icons/icon128.png"
        },
        "background": {
            "service_worker": "background.js"
        }
    }


def generate_background(idea):
    """Generate background.js with LemonSqueezy license validation."""
    prefix = license_prefix(idea['slug'])
    return f'''/* =============================================
   {idea['name']} - Background Service Worker
   ============================================= */

async function isAdminKey(k) {{
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(k));
  const hex = [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
  return hex === '{ADMIN_KEY_HASH}';
}}

const LS_API = 'https://api.lemonsqueezy.com/v1';
const LS_CHECKOUT_URL = 'https://bananaware.lemonsqueezy.com/checkout/buy/PLACEHOLDER';

async function getLicense() {{
  const data = await chrome.storage.sync.get({{ {prefix}LicenseKey: null, {prefix}LicenseValid: false }});
  return {{ key: data.{prefix}LicenseKey ?? null, valid: data.{prefix}LicenseValid ?? false }};
}}

async function setLicense(key, valid) {{
  await chrome.storage.sync.set({{ {prefix}LicenseKey: key ?? null, {prefix}LicenseValid: valid ?? false }});
}}

async function validateLicense(key) {{
  if (await isAdminKey(key)) return true;
  try {{
    const resp = await fetch(`${{LS_API}}/licenses/validate`, {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ license_key: key }}),
    }});
    if (!resp.ok) return false;
    const json = await resp.json();
    return json.valid === true;
  }} catch {{
    return false;
  }}
}}

async function activateLicense(key) {{
  if (await isAdminKey(key)) {{
    await setLicense(key, true);
    return {{ success: true }};
  }}
  try {{
    const resp = await fetch(`${{LS_API}}/licenses/activate`, {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ license_key: key, instance_name: '{idea['slug']}' }}),
    }});
    const json = await resp.json();
    if (json.activated === true) {{
      await setLicense(key, true);
      return {{ success: true }};
    }}
    return {{ success: false, error: json.error || 'Invalid license' }};
  }} catch (e) {{
    return {{ success: false, error: e.message }};
  }}
}}

async function isPro() {{
  const lic = await getLicense();
  return lic.valid === true;
}}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {{
  if (msg.type === 'GET_CHECKOUT_URL') {{
    sendResponse({{ url: LS_CHECKOUT_URL }});
    return false;
  }}
  if (msg.type === 'CHECK_PRO') {{
    isPro().then(valid => sendResponse({{ valid }}));
    return true;
  }}
  if (msg.type === 'ACTIVATE_LICENSE') {{
    activateLicense(msg.key).then(sendResponse);
    return true;
  }}
  if (msg.type === 'DEACTIVATE_LICENSE') {{
    setLicense(null, false).then(() => sendResponse({{ success: true }}));
    return true;
  }}
}});

chrome.runtime.onInstalled.addListener(({{ reason }}) => {{
  if (reason === 'install') {{
    chrome.tabs.create({{ url: chrome.runtime.getURL('onboarding.html') }});
  }}
}});
'''


def generate_popup_html(idea):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{idea['name']}</title>
  <link rel="stylesheet" href="popup.css">
</head>
<body>
  <div class="popup">
    <header>
      <h1>{idea['name']}</h1>
      <span id="proBadge" class="pro-badge hidden">PRO</span>
    </header>

    <div class="main">
      <p class="tagline">{idea['tagline']}</p>

      <div class="features">
        <h3>Features</h3>
        <ul>
          {''.join(f'<li>{f}</li>' for f in idea['free_features'])}
        </ul>
      </div>
    </div>

    <div id="upgradeSection" class="upgrade">
      <h3>Upgrade to Pro</h3>
      <ul class="pro-list">
        {''.join(f'<li>{f}</li>' for f in idea['pro_features'])}
      </ul>
      <button id="buyBtn" class="btn-buy">Get Pro - €1.49</button>
      <button id="alreadyBoughtBtn" class="btn-link">Already bought? Enter license key</button>
      <div id="licenseSection" class="license-section hidden">
        <input type="text" id="licenseInput" placeholder="XXXX-XXXX-XXXX-XXXX">
        <button id="activateBtn">Activate</button>
        <p id="licenseMsg" class="license-msg hidden"></p>
      </div>
    </div>
  </div>
  <script src="popup.js"></script>
</body>
</html>
'''


def generate_popup_js(idea):
    return f'''document.addEventListener('DOMContentLoaded', async () => {{
  const proBadge = document.getElementById('proBadge');
  const upgradeSection = document.getElementById('upgradeSection');
  const buyBtn = document.getElementById('buyBtn');
  const alreadyBoughtBtn = document.getElementById('alreadyBoughtBtn');
  const licenseSection = document.getElementById('licenseSection');
  const licenseInput = document.getElementById('licenseInput');
  const activateBtn = document.getElementById('activateBtn');
  const licenseMsg = document.getElementById('licenseMsg');

  // Check Pro status
  chrome.runtime.sendMessage({{ type: 'CHECK_PRO' }}, res => {{
    if (res && res.valid) {{
      proBadge.classList.remove('hidden');
      upgradeSection.classList.add('hidden');
    }}
  }});

  // Buy button -> open checkout + show license input
  buyBtn.addEventListener('click', () => {{
    chrome.runtime.sendMessage({{ type: 'GET_CHECKOUT_URL' }}, res => {{
      if (res && res.url) chrome.tabs.create({{ url: res.url }});
    }});
    licenseSection.classList.remove('hidden');
    licenseInput.focus();
  }});

  // Already bought toggle
  alreadyBoughtBtn.addEventListener('click', () => {{
    licenseSection.classList.toggle('hidden');
    if (!licenseSection.classList.contains('hidden')) licenseInput.focus();
  }});

  // Activate license
  activateBtn.addEventListener('click', async () => {{
    const key = licenseInput.value.trim();
    if (!key) return;
    activateBtn.disabled = true;
    licenseMsg.textContent = 'Activating...';
    licenseMsg.classList.remove('hidden');
    chrome.runtime.sendMessage({{ type: 'ACTIVATE_LICENSE', key }}, res => {{
      activateBtn.disabled = false;
      if (res && res.success) {{
        licenseMsg.textContent = 'OK! License activated.';
        setTimeout(() => location.reload(), 1000);
      }} else {{
        licenseMsg.textContent = 'Invalid license key.';
      }}
    }});
  }});

  licenseInput.addEventListener('keydown', e => {{
    if (e.key === 'Enter') activateBtn.click();
  }});
}});
'''


def generate_popup_css(idea):
    c1 = idea['color_primary']
    c2 = idea['color_secondary']
    return f''':root {{
  --c1: {c1};
  --c2: {c2};
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  width: 360px;
  color: #2d3436;
}}
.popup {{ padding: 18px; }}
header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}}
header h1 {{ font-size: 18px; color: var(--c1); }}
.pro-badge {{
  background: linear-gradient(135deg, var(--c1), var(--c2));
  color: white;
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 700;
}}
.hidden {{ display: none !important; }}
.tagline {{ color: #636e72; font-size: 13px; margin-bottom: 14px; }}
.features h3, .upgrade h3 {{ font-size: 13px; margin-bottom: 8px; color: #2d3436; }}
.features ul, .pro-list {{ list-style: none; }}
.features li, .pro-list li {{
  padding: 6px 0 6px 20px;
  position: relative;
  font-size: 13px;
  color: #555;
}}
.features li::before, .pro-list li::before {{
  content: '\\2713';
  position: absolute;
  left: 0;
  color: var(--c1);
  font-weight: bold;
}}
.upgrade {{
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid #eee;
}}
.btn-buy {{
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, var(--c1), var(--c2));
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  margin-top: 10px;
}}
.btn-link {{
  width: 100%;
  padding: 8px;
  background: transparent;
  color: var(--c1);
  border: 1px solid #eee;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  margin-top: 6px;
}}
.license-section {{ margin-top: 10px; }}
.license-section input {{
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-family: monospace;
  font-size: 12px;
}}
.license-section button {{
  width: 100%;
  padding: 8px;
  margin-top: 6px;
  background: var(--c1);
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
}}
.license-msg {{ font-size: 12px; margin-top: 6px; color: #636e72; }}
'''


def generate_onboarding(idea):
    c1 = idea['color_primary']
    c2 = idea['color_secondary']
    return f'''<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Welcome to {idea['name']}</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: linear-gradient(135deg, {c1}, {c2});
      color: white;
      min-height: 100vh;
      margin: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 40px 20px;
    }}
    .container {{
      max-width: 600px;
      text-align: center;
    }}
    h1 {{ font-size: 2.5rem; margin-bottom: 12px; }}
    .tagline {{ font-size: 1.2rem; opacity: 0.9; margin-bottom: 32px; }}
    .feature {{
      background: rgba(255,255,255,0.15);
      padding: 16px;
      border-radius: 10px;
      margin-bottom: 10px;
      text-align: left;
    }}
    .feature h3 {{ font-size: 1rem; margin-bottom: 4px; }}
    .feature p {{ font-size: 0.9rem; opacity: 0.85; }}
    .btn {{
      display: inline-block;
      background: white;
      color: {c1};
      padding: 12px 32px;
      border-radius: 8px;
      font-weight: 700;
      text-decoration: none;
      margin-top: 24px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <h1>Welcome to {idea['name']}!</h1>
    <p class="tagline">{idea['tagline']}</p>
    <div>
      {''.join(f'<div class="feature"><h3>{f}</h3></div>' for f in idea['free_features'])}
    </div>
    <p style="margin-top:30px;opacity:0.7;font-size:0.85rem;">
      Click the extension icon in your toolbar to get started.
    </p>
  </div>
</body>
</html>
'''


def generate_extension(idea):
    """Generate the full extension folder."""
    ext_path = os.path.join(EXT_BASE, idea['slug'])
    os.makedirs(ext_path, exist_ok=True)
    os.makedirs(os.path.join(ext_path, 'popup'), exist_ok=True)
    os.makedirs(os.path.join(ext_path, 'icons'), exist_ok=True)

    # manifest
    with open(os.path.join(ext_path, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(generate_manifest(idea), f, indent=2)

    # background
    with open(os.path.join(ext_path, 'background.js'), 'w', encoding='utf-8') as f:
        f.write(generate_background(idea))

    # popup
    with open(os.path.join(ext_path, 'popup', 'popup.html'), 'w', encoding='utf-8') as f:
        f.write(generate_popup_html(idea))
    with open(os.path.join(ext_path, 'popup', 'popup.js'), 'w', encoding='utf-8') as f:
        f.write(generate_popup_js(idea))
    with open(os.path.join(ext_path, 'popup', 'popup.css'), 'w', encoding='utf-8') as f:
        f.write(generate_popup_css(idea))

    # onboarding
    with open(os.path.join(ext_path, 'onboarding.html'), 'w', encoding='utf-8') as f:
        f.write(generate_onboarding(idea))

    return ext_path
