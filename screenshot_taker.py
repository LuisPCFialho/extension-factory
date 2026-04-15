# -*- coding: utf-8 -*-
"""
Take real popup screenshot using Playwright, then generate pro screenshot with mockup.
"""
import os, time, json, shutil
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageFilter

EXT_BASE = r'C:\Apps\Extensões'
ICONS_BASE = r'C:\Apps\Extensões\Icones'
FONT_BOLD = 'C:/Windows/Fonts/segoeuib.ttf'
FONT_REG = 'C:/Windows/Fonts/segoeui.ttf'


def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def take_popup_screenshot(idea):
    """Use Playwright to load the extension and capture its popup."""
    ext_path = os.path.join(EXT_BASE, idea['slug'])
    output_dir = os.path.join(ICONS_BASE, idea['cws_name'])
    os.makedirs(output_dir, exist_ok=True)

    if not os.path.exists(os.path.join(ext_path, 'manifest.json')):
        return False

    profile_dir = os.path.join(EXT_BASE, '_chrome_profiles', idea['slug'])
    if os.path.exists(profile_dir):
        shutil.rmtree(profile_dir, ignore_errors=True)
    os.makedirs(profile_dir, exist_ok=True)

    with sync_playwright() as p:
        try:
            context = p.chromium.launch_persistent_context(
                profile_dir, headless=False,
                args=[f'--disable-extensions-except={ext_path}', f'--load-extension={ext_path}', '--no-first-run'],
                viewport={'width': 1280, 'height': 800},
            )
            time.sleep(3)

            # Find extension ID via chrome://extensions
            page = context.new_page()
            page.goto('chrome://extensions')
            time.sleep(2)
            result = page.evaluate('''() => {
                try {
                    const mgr = document.querySelector('extensions-manager');
                    const root = mgr.shadowRoot;
                    const il = root.querySelector('#items-list') || root.querySelector('extensions-item-list');
                    const sr = il.shadowRoot;
                    const items = sr.querySelectorAll('extensions-item');
                    return Array.from(items).map(i => i.getAttribute('id')).filter(Boolean);
                } catch(e) { return null; }
            }''')
            page.close()

            if not result or not result[0]:
                context.close()
                return False

            ext_id = result[0]

            with open(os.path.join(ext_path, 'manifest.json'), 'r', encoding='utf-8') as f:
                manifest = json.load(f)
            popup = manifest.get('action', {}).get('default_popup', 'popup/popup.html')

            # Take popup screenshot
            page = context.new_page()
            page.set_viewport_size({'width': 1280, 'height': 800})
            page.goto(f'chrome-extension://{ext_id}/{popup}')
            time.sleep(2)
            page.screenshot(path=os.path.join(output_dir, 'screenshot1.png'))

            # Take onboarding screenshot
            if os.path.exists(os.path.join(ext_path, 'onboarding.html')):
                page.goto(f'chrome-extension://{ext_id}/onboarding.html')
                time.sleep(2)
                page.screenshot(path=os.path.join(output_dir, 'screenshot2.png'))

            page.close()
            context.close()

            shutil.rmtree(profile_dir, ignore_errors=True)
            return True
        except Exception as e:
            print(f"  Screenshot error: {e}")
            try:
                context.close()
            except:
                pass
            return False


def generate_pro_screenshot(idea):
    """Create the final 1280x800 pro screenshot with mockup."""
    icon_folder = os.path.join(ICONS_BASE, idea['cws_name'])
    popup_path = os.path.join(icon_folder, 'screenshot1.png')
    out_path = os.path.join(icon_folder, 'screenshot_pro.png')

    if not os.path.exists(popup_path):
        return False

    W, H = 1280, 800
    rgb1 = hex_to_rgb(idea['color_primary'])
    rgb2 = hex_to_rgb(idea['color_secondary'])

    # Gradient
    img = Image.new('RGB', (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        for x in range(W):
            t = (x / W * 0.7 + y / H * 0.3)
            r = int(rgb1[0] + (rgb2[0] - rgb1[0]) * t)
            g = int(rgb1[1] + (rgb2[1] - rgb1[1]) * t)
            b = int(rgb1[2] + (rgb2[2] - rgb1[2]) * t)
            img.putpixel((x, y), (r, g, b))

    # Overlay circles
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([-150, -150, 350, 350], fill=(255, 255, 255, 12))
    od.ellipse([900, 500, 1500, 1100], fill=(255, 255, 255, 8))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(img)

    # Centered popup
    popup = Image.open(popup_path)
    pw, ph = popup.size
    scale = min(900 / pw, 650 / ph, 1.5)
    new_w, new_h = int(pw * scale), int(ph * scale)
    popup = popup.resize((new_w, new_h), Image.LANCZOS)
    px, py = (W - new_w) // 2, (H - new_h) // 2

    img_rgba = img.convert('RGBA')

    # Shadow
    shadow = Image.new('RGBA', (new_w + 40, new_h + 40), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([15, 15, new_w + 25, new_h + 25], radius=16, fill=(0, 0, 0, 60))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))
    img_rgba.paste(shadow, (px - 15, py - 5), shadow)

    # White frame
    frame = Image.new('RGBA', (new_w + 12, new_h + 12), (255, 255, 255, 245))
    img_rgba.paste(frame, (px - 6, py - 6), frame)

    popup_rgba = popup.convert('RGBA')
    img_rgba.paste(popup_rgba, (px, py), popup_rgba)
    img = img_rgba.convert('RGB')
    draw = ImageDraw.Draw(img)

    # Icon + name top-left
    icon_path = os.path.join(icon_folder, 'Grande.png')
    if os.path.exists(icon_path):
        icon = Image.open(icon_path).convert('RGBA')
        icon_small = icon.resize((36, 36), Image.LANCZOS)
        img_rgba = img.convert('RGBA')
        temp = Image.new('RGBA', img_rgba.size, (0, 0, 0, 0))
        temp.paste(icon_small, (24, 20), icon_small)
        img = Image.alpha_composite(img_rgba, temp).convert('RGB')
        draw = ImageDraw.Draw(img)

    try:
        fn_name = ImageFont.truetype(FONT_BOLD, 18)
        fn_badge = ImageFont.truetype(FONT_BOLD, 13)
        fn_bottom = ImageFont.truetype(FONT_REG, 13)
    except:
        fn_name = fn_badge = fn_bottom = ImageFont.load_default()

    draw.text((68, 26), idea['cws_name'], fill=(255, 255, 255, 230), font=fn_name)

    # PRO badge
    draw.rounded_rectangle([W - 110, 18, W - 20, 44], radius=13, fill=(255, 255, 255, 200))
    draw.text((W - 100, 22), "PRO \u20ac1.49", fill=rgb1, font=fn_badge)

    # Bottom text
    draw.text((24, H - 28), "Chrome Extension by BananaWare  |  Privacy-first", fill=(255, 255, 255, 140), font=fn_bottom)

    img.save(out_path, 'PNG')
    return True
