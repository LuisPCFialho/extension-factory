# -*- coding: utf-8 -*-
"""
Upload to Chrome Web Store, create LemonSqueezy product, publish.
"""
import os, json, time, zipfile, urllib.request, urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

# Load credentials from config.py (copy config.example.py to config.py)
try:
    from config import (
        EXT_BASE, ICONS_BASE, PRIVACY_BASE, LANDING_BASE, DEV_ID,
        CWS_CLIENT_ID, CWS_CLIENT_SECRET, CWS_TOKENS_FILE
    )
except ImportError:
    raise ImportError("Please copy config.example.py to config.py and fill in your credentials.")


def build_zip(idea):
    """Build extension ZIP."""
    src = os.path.join(EXT_BASE, idea['slug'])
    zip_dir = os.path.join(EXT_BASE, '_zips')
    os.makedirs(zip_dir, exist_ok=True)
    zip_path = os.path.join(zip_dir, f"{idea['slug']}.zip")

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git')]
            for f in files:
                if not f.endswith(('.py', '.zip')):
                    full = os.path.join(root, f)
                    zf.write(full, os.path.relpath(full, src))
    return zip_path


def refresh_cws_token():
    """Refresh the Chrome Web Store OAuth token."""
    with open(CWS_TOKENS_FILE, 'r') as f:
        tokens = json.load(f)

    data = urllib.parse.urlencode({
        'client_id': CWS_CLIENT_ID,
        'client_secret': CWS_CLIENT_SECRET,
        'refresh_token': tokens['refresh_token'],
        'grant_type': 'refresh_token'
    }).encode()
    req = urllib.request.Request('https://oauth2.googleapis.com/token', data=data)
    resp = urllib.request.urlopen(req)
    new_tokens = json.loads(resp.read())
    tokens['access_token'] = new_tokens['access_token']
    with open(CWS_TOKENS_FILE, 'w') as f:
        json.dump(tokens, f, indent=2)
    return tokens['access_token']


def upload_to_cws(zip_path):
    """Upload extension ZIP to Chrome Web Store."""
    token = refresh_cws_token()

    with open(zip_path, 'rb') as f:
        zip_data = f.read()

    req = urllib.request.Request(
        'https://www.googleapis.com/upload/chromewebstore/v1.1/items',
        data=zip_data,
        headers={
            'Authorization': f'Bearer {token}',
            'x-goog-api-version': '2',
        },
        method='POST'
    )
    try:
        resp = urllib.request.urlopen(req)
        result = json.loads(resp.read())
        if result.get('uploadState') == 'SUCCESS':
            return result['id']
        else:
            print(f"  Upload failed: {result.get('itemError', result)}")
            return None
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code}: {e.read().decode()[:200]}")
        return None


def create_landing_page(idea):
    """Push landing page to the public GitHub Pages repo."""
    import base64
    import subprocess

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{idea['name']} - Chrome Extension</title>
  <meta name="description" content="{idea['short_desc']}">
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #2d3436; line-height: 1.6; }}
    .hero {{
      background: linear-gradient(135deg, {idea['color_primary']}, {idea['color_secondary']});
      color: white; text-align: center; padding: 80px 20px 60px;
    }}
    .hero h1 {{ font-size: 2.8rem; margin-bottom: 16px; font-weight: 800; }}
    .hero p {{ font-size: 1.25rem; max-width: 600px; margin: 0 auto 32px; opacity: 0.95; }}
    .cta {{ display: inline-block; background: white; color: {idea['color_primary']}; padding: 14px 36px; border-radius: 8px; text-decoration: none; font-weight: 700; }}
    .section {{ max-width: 900px; margin: 0 auto; padding: 60px 20px; }}
    .section h2 {{ font-size: 2rem; margin-bottom: 12px; color: {idea['color_primary']}; }}
    .features {{ display: flex; gap: 40px; flex-wrap: wrap; }}
    .features-col {{ flex: 1; min-width: 280px; }}
    .features-col h3 {{ font-size: 1.3rem; margin-bottom: 12px; color: {idea['color_primary']}; }}
    .features-col ul {{ list-style: none; }}
    .features-col li {{ padding: 8px 0 8px 24px; position: relative; }}
    .features-col li::before {{ content: "\\2713"; position: absolute; left: 0; color: {idea['color_primary']}; font-weight: bold; }}
    .privacy {{ background: #f8f9fa; text-align: center; padding: 40px 20px; }}
    .footer {{ text-align: center; padding: 30px 20px; color: #b2bec3; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <div class="hero">
    <h1>{idea['tagline']}</h1>
    <p>{idea['short_desc']}</p>
    <a class="cta" href="https://chromewebstore.google.com/search/{urllib.parse.quote(idea['name'])}" target="_blank">Install on Chrome</a>
  </div>
  <div class="section">
    <h2>Features</h2>
    <div class="features">
      <div class="features-col">
        <h3>Free</h3>
        <ul>{''.join(f'<li>{f}</li>' for f in idea['free_features'])}</ul>
      </div>
      <div class="features-col">
        <h3>Pro - &#8364;1.49 one-time</h3>
        <ul>{''.join(f'<li>{f}</li>' for f in idea['pro_features'])}</ul>
      </div>
    </div>
  </div>
  <div class="privacy">
    <p>All data stays on your device. <a href="{PRIVACY_BASE}/{idea['slug']}.html">Privacy Policy</a></p>
  </div>
  <div class="footer">&copy; 2026 BananaWare</div>
</body>
</html>"""

    # Also create a simple privacy policy
    privacy_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>{idea['name']} - Privacy Policy</title>
<style>body{{font-family:-apple-system,sans-serif;max-width:800px;margin:40px auto;padding:20px;line-height:1.6;color:#333}}h1{{color:{idea['color_primary']}}}</style>
</head><body>
<h1>{idea['name']} - Privacy Policy</h1>
<p><strong>Effective date:</strong> 2026-04-15</p>
<h2>Data Collection</h2>
<p>{idea['name']} does NOT collect, store, or transmit any personal user data to external servers. All data is stored locally on your device using chrome.storage.</p>
<h2>External Communication</h2>
<p>The extension makes HTTPS calls exclusively to api.lemonsqueezy.com for Pro license key validation. Only the license key string is transmitted.</p>
<h2>Permissions</h2>
<p>The extension requests only the permissions necessary for its core functionality. All data processing happens locally in your browser.</p>
<h2>Contact</h2>
<p>For questions: <a href="mailto:luispcfialho@gmail.com">luispcfialho@gmail.com</a></p>
</body></html>"""

    # Push both via gh CLI
    for name, content in [(f"landing/{idea['slug']}/index.html", html),
                          (f"{idea['slug']}.html", privacy_html)]:
        b64 = base64.b64encode(content.encode('utf-8')).decode('ascii')
        cmd = [
            'gh', 'api', 'repos/LuisPCFialho/chrome-ext-privacy-policies/contents/' + name,
            '-X', 'PUT',
            '-f', f'message=Add {idea["name"]} pages',
            '-f', f'content={b64}',
            '-f', 'branch=main'
        ]
        try:
            subprocess.run(cmd, capture_output=True, timeout=30)
        except:
            pass


def create_zip_and_upload(idea):
    """Build ZIP and upload to Chrome Web Store. Returns (zip_path, cws_item_id)."""
    zip_path = build_zip(idea)
    print(f"  ZIP built: {os.path.getsize(zip_path)/1024:.1f} KB")

    item_id = upload_to_cws(zip_path)
    if item_id:
        print(f"  CWS item ID: {item_id}")

    return zip_path, item_id


from config import LS_EMAIL, LS_PASSWORD


def ensure_lemon_login(driver):
    """Make sure we are logged into LemonSqueezy. Returns True if logged in."""
    driver.execute_script("window.open('https://app.lemonsqueezy.com/dashboard', '_blank');")
    time.sleep(3)
    # Switch to LS tab
    for h in driver.window_handles:
        driver.switch_to.window(h)
        if 'lemonsqueezy.com' in driver.current_url:
            break
    time.sleep(3)

    # Check if login page is showing
    if 'login' in driver.current_url or 'auth' in driver.current_url:
        # Fill login form
        try:
            email_inp = driver.find_element(By.CSS_SELECTOR, 'input[type="email"]')
            email_inp.clear()
            email_inp.send_keys(LS_EMAIL)
            time.sleep(0.5)
            pwd_inp = driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
            pwd_inp.clear()
            pwd_inp.send_keys(LS_PASSWORD)
            time.sleep(0.5)
            for b in driver.find_elements(By.CSS_SELECTOR, 'button'):
                if b.is_displayed() and ('sign in' in b.text.lower() or 'log in' in b.text.lower()):
                    b.click()
                    break
            # Wait for redirect to dashboard
            for _ in range(20):
                time.sleep(2)
                if 'dashboard' in driver.current_url or 'products' in driver.current_url:
                    return True
            return False
        except Exception as e:
            print(f"  LS login error: {e}")
            return False
    return True


def create_lemon_product_selenium(idea):
    """
    Create LemonSqueezy product via browser automation (requires Chrome with CDP).
    Logs in automatically using stored credentials.
    Returns product ID or None.
    """
    try:
        opts = Options()
        opts.add_experimental_option('debuggerAddress', '127.0.0.1:9222')
        driver = webdriver.Chrome(options=opts)

        # Ensure LemonSqueezy login
        if not ensure_lemon_login(driver):
            print("  LS login failed")
            return None

        # Navigate to products list
        driver.get('https://app.lemonsqueezy.com/products')
        time.sleep(4)

        # Click "New Product"
        for b in driver.find_elements(By.CSS_SELECTOR, 'button'):
            try:
                if b.is_displayed() and 'new product' in b.text.lower():
                    b.click()
                    break
            except:
                pass

        time.sleep(4)

        # Fill name
        inputs = driver.find_elements(By.CSS_SELECTOR, 'input[type="text"]')
        for inp in inputs:
            try:
                if inp.is_displayed():
                    inp.clear()
                    inp.send_keys(f"{idea['name']} Pro")
                    break
            except:
                pass

        time.sleep(1)

        # Click Create Product button
        for b in driver.find_elements(By.CSS_SELECTOR, 'button'):
            try:
                txt = b.text.lower()
                if b.is_displayed() and ('create' in txt or 'add' in txt or 'save' in txt):
                    b.click()
                    break
            except:
                pass

        time.sleep(5)

        # Set price to 1.49 using JS (Angular setter)
        driver.execute_script("""
            var inputs = document.querySelectorAll('input[type="text"]');
            for (var inp of inputs) {
                if (!inp.offsetParent) continue;
                var val = inp.value || '';
                if (val === '9.99' || val === '0.00' || val === '0') {
                    var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                    setter.call(inp, '1.49');
                    inp.dispatchEvent(new Event('input', {bubbles: true}));
                    inp.dispatchEvent(new Event('change', {bubbles: true}));
                    break;
                }
            }
        """)
        time.sleep(1)

        # Save
        for b in driver.find_elements(By.CSS_SELECTOR, 'button'):
            try:
                if b.is_displayed() and 'save' in b.text.lower():
                    b.click()
                    break
            except:
                pass
        time.sleep(5)

        # Extract product ID from URL
        import re
        match = re.search(r'/products/(\d+)', driver.current_url)
        if match:
            return match.group(1)
        return None
    except Exception as e:
        print(f"  Lemon product creation error: {e}")
        return None


def update_ext_checkout_url(idea, checkout_url):
    """Update LS_CHECKOUT_URL in background.js."""
    import re
    bg_path = os.path.join(EXT_BASE, idea['slug'], 'background.js')
    if not os.path.exists(bg_path):
        return False

    with open(bg_path, 'r', encoding='utf-8') as f:
        content = f.read()

    content = re.sub(
        r"const LS_CHECKOUT_URL = '[^']*'",
        f"const LS_CHECKOUT_URL = '{checkout_url}'",
        content
    )

    with open(bg_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return True


def fill_cws_listing(idea, item_id):
    """Fill CWS store listing + privacy tabs via Selenium CDP."""
    opts = Options()
    opts.add_experimental_option('debuggerAddress', '127.0.0.1:9222')
    driver = webdriver.Chrome(options=opts)

    for h in driver.window_handles:
        driver.switch_to.window(h)
        if 'chrome.google.com' in driver.current_url:
            break

    icon_folder = os.path.join(ICONS_BASE, idea['cws_name'])

    # ---- LISTING ----
    driver.get(f'https://chrome.google.com/webstore/devconsole/{DEV_ID}/{item_id}/edit')
    time.sleep(8)

    # Description
    def exec_insert(idx, text):
        escaped = text.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
        driver.execute_script(f"""
            var ta = document.querySelectorAll('textarea')[{idx}];
            if (!ta) return;
            ta.focus(); ta.click();
            document.execCommand('selectAll', false, null);
            document.execCommand('insertText', false, '{escaped}');
            ta.dispatchEvent(new Event('input', {{bubbles: true}}));
            ta.dispatchEvent(new Event('change', {{bubbles: true}}));
        """)

    full_desc = f"{idea['tagline']}\n\nFree Features:\n" + '\n'.join(f'- {f}' for f in idea['free_features']) + \
                f"\n\nPro Features (1.49 EUR one-time):\n" + '\n'.join(f'- {f}' for f in idea['pro_features']) + \
                "\n\nAll data stays on your device. No tracking, no accounts. Privacy-first design."
    exec_insert(0, full_desc)
    time.sleep(1)

    # Category dropdown
    driver.execute_script("""
        var selects = document.querySelectorAll('.VfPpkd-TkwUic');
        for (var s of selects) {
            var l = s.querySelector('.VfPpkd-NLUYnc-V67aGc');
            if (l && l.textContent.indexOf('Categoria') > -1) { s.click(); break; }
        }
    """)
    time.sleep(2)
    cat = idea.get('category', 'Ferramentas para programadores')
    driver.execute_script(f"""
        var items = document.querySelectorAll('[role=option], li');
        for (var item of items) {{
            if (item.offsetParent && item.textContent.trim().indexOf('{cat}') > -1) {{
                item.click(); return;
            }}
        }}
    """)
    time.sleep(2)

    # Language dropdown
    driver.execute_script("""
        var selects = document.querySelectorAll('.VfPpkd-TkwUic');
        for (var s of selects) {
            var l = s.querySelector('.VfPpkd-NLUYnc-V67aGc');
            if (l && l.textContent.indexOf('Idioma') > -1) { s.click(); break; }
        }
    """)
    time.sleep(2)
    driver.execute_script("""
        var items = document.querySelectorAll('[role=option], li');
        for (var item of items) {
            if (item.offsetParent) {
                var t = item.textContent.trim().toLowerCase();
                if (t === 'english' || t === 'inglês') { item.click(); return; }
            }
        }
    """)
    time.sleep(2)

    # Upload files - file input 0 is the STORE ICON (128x128)
    file_inputs = driver.find_elements(By.CSS_SELECTOR, 'input[type="file"]')
    files_to_upload = [
        (0, os.path.join(icon_folder, '128.png')),                              # Store icon 128x128
        (1, os.path.join(icon_folder, 'screenshot_pro.png')),                   # Screenshot
        (2, os.path.join(icon_folder, 'Imagem promocional pequena.jpg')),       # Small promo 440x280
        (3, os.path.join(icon_folder, 'Imagem promocional de letreiro.jpg')),   # Large promo 1400x560
    ]
    for idx, path in files_to_upload:
        if idx < len(file_inputs) and os.path.exists(path):
            try:
                file_inputs[idx].send_keys(path)
                time.sleep(3)
            except:
                pass

    # Homepage URL
    homepage = f'{LANDING_BASE}/{idea["slug"]}/'
    driver.execute_script(f"""
        var inputs = document.querySelectorAll('input');
        for (var inp of inputs) {{
            if (!inp.offsetParent || !inp.getAttribute('maxlength')) continue;
            var parent = inp.closest('div');
            if (!parent) continue;
            var ptxt = parent.textContent.toLowerCase().substring(0, 100);
            if ((ptxt.indexOf('gina inicial') > -1 || ptxt.indexOf('apoio') > -1) && !inp.value) {{
                inp.focus(); inp.click();
                document.execCommand('insertText', false, '{homepage}');
                inp.dispatchEvent(new Event('input', {{bubbles: true}}));
            }}
        }}
    """)
    time.sleep(1)

    # Save
    driver.execute_script("var b=document.querySelectorAll('button');for(var x of b){if(x.offsetParent&&x.textContent.toLowerCase().indexOf('guardar')>-1){x.click();break;}}")
    time.sleep(5)

    # ---- PRIVACY ----
    driver.get(f'https://chrome.google.com/webstore/devconsole/{DEV_ID}/{item_id}/edit/privacy')
    time.sleep(8)

    privacy_texts = [
        f"This extension provides {idea['tagline'].lower()}. All data is stored and processed locally.",
        "Used to save user preferences and Pro license state locally. No data transmitted externally.",
        "Required to detect and interact with browser tabs for the extension core functionality.",
        "Required to interact with the current active tab when the user activates the extension.",
        "Required to inject extension functionality scripts into the current web page.",
        "Used to schedule periodic background tasks for monitoring features.",
        "Used to send desktop notifications to alert the user about detected events.",
        "Used solely to validate the Pro license key via api.lemonsqueezy.com. No other external calls.",
        "This extension does not use remote code. All JavaScript bundled locally.",
    ]

    ta_count = driver.execute_script('return document.querySelectorAll("textarea").length')
    for idx in range(min(ta_count, len(privacy_texts))):
        val = driver.execute_script(f'return (document.querySelectorAll("textarea")[{idx}].value||"")')
        if len(val) < 10:
            exec_insert(idx, privacy_texts[idx])
            time.sleep(0.3)
    for idx in range(len(privacy_texts), ta_count):
        val = driver.execute_script(f'return (document.querySelectorAll("textarea")[{idx}].value||"")')
        if len(val) < 10:
            exec_insert(idx, "Required for the extension core functionality.")
            time.sleep(0.3)

    # No remote code radio
    driver.execute_script("""
        var r = document.querySelectorAll('input[type=radio]');
        if (r.length >= 1 && !r[0].checked) r[0].click();
    """)
    time.sleep(0.5)

    # Privacy policy URL
    privacy_url = f'{PRIVACY_BASE}/{idea["slug"]}.html'
    driver.execute_script(f"""
        var inputs = document.querySelectorAll('input');
        for (var inp of inputs) {{
            if (!inp.offsetParent) continue;
            var parent = inp;
            for (var i = 0; i < 5; i++) {{
                parent = parent.parentElement;
                if (!parent) break;
                var t = parent.textContent.toLowerCase();
                if (t.indexOf('privacidade') > -1 || t.indexOf('privacy') > -1) {{
                    if (!inp.value && inp.getAttribute('maxlength')) {{
                        inp.focus(); inp.click();
                        document.execCommand('insertText', false, '{privacy_url}');
                        inp.dispatchEvent(new Event('input', {{bubbles: true}}));
                        break;
                    }}
                }}
            }}
        }}
    """)
    time.sleep(1)

    # Scroll down for data certification section
    driver.execute_script('window.scrollTo(0, document.body.scrollHeight)')
    time.sleep(2)

    # Click the 3 data certification checkboxes (at the bottom of privacy tab)
    # These are REQUIRED to publish:
    # 1. "Não vendo nem transfiro dados de utilizadores para terceiros..."
    # 2. "Não utilizo nem transfiro dados do utilizador para efeitos não relacionados com o propósito único..."
    # 3. "Não utilizo nem transfiro os dados do utilizador para determinar a solvabilidade..."
    driver.execute_script("""
        var cbs = document.querySelectorAll('input[type=checkbox]');
        var clicked = 0;
        for (var cb of cbs) {
            if (!cb.offsetParent || cb.checked) continue;

            // Get label text from multiple sources
            var label = cb.closest('label');
            var text = '';
            if (label) {
                text = label.textContent.toLowerCase();
            }
            if (!text || text.length < 20) {
                var p = cb.parentElement;
                for (var i = 0; i < 6 && p; i++) {
                    var t = p.textContent.toLowerCase();
                    if (t.length > 30 && t.length < 500) {
                        text = t;
                        break;
                    }
                    p = p.parentElement;
                }
            }

            // Check 1: "Não vendo nem transfiro dados..."
            if (text.indexOf('vendo') > -1 && text.indexOf('transfiro') > -1) {
                cb.click();
                clicked++;
                continue;
            }

            // Check 2: "Não utilizo...propósito único"
            if (text.indexOf('utilizo') > -1 && text.indexOf('prop') > -1 && text.indexOf('nico') > -1) {
                cb.click();
                clicked++;
                continue;
            }

            // Check 3: "Não utilizo...solvabilidade/empréstimo"
            if (text.indexOf('solvabilidade') > -1 || text.indexOf('empr') > -1) {
                cb.click();
                clicked++;
                continue;
            }

            // Also the generic "Certifico" checkbox if present
            if (text.indexOf('certifico') > -1) {
                cb.click();
                clicked++;
            }
        }
        return clicked;
    """)
    time.sleep(2)

    # Save
    driver.execute_script("var b=document.querySelectorAll('button');for(var x of b){if(x.offsetParent&&x.textContent.toLowerCase().indexOf('guardar')>-1){x.click();break;}}")
    time.sleep(5)
