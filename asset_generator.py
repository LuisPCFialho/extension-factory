# -*- coding: utf-8 -*-
"""
Generate icons (using Pollinations AI), promo images, and assets for a new extension.
"""
import os, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

ICONS_BASE = r'C:\Apps\Extensões\Icones'
FONT_BOLD = 'C:/Windows/Fonts/segoeuib.ttf'
FONT_REG = 'C:/Windows/Fonts/segoeui.ttf'


def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def remove_white_bg(img):
    img = img.convert('RGBA')
    data = np.array(img)
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    white_mask = (r > 240) & (g > 240) & (b > 240)
    data[white_mask] = [255, 255, 255, 0]
    return Image.fromarray(data)


def download_icon_from_pollinations(idea, out_path):
    """Download an icon from Pollinations AI."""
    c1 = idea['color_primary']
    prompt = f"App icon for {idea['name']} chrome extension. {idea['icon_concept']}. Modern 3D style with rounded square shape. {c1} gradient background. Clean vector-like design. PNG with transparency. No text. 1024x1024. Professional app store icon."
    # URL-encode prompt
    import urllib.parse
    encoded = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&nologo=true&private=true"

    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as resp:
            with open(out_path, 'wb') as f:
                f.write(resp.read())
        return True
    except Exception as e:
        print(f"  Pollinations error: {e}")
        return False


def generate_fallback_icon(idea, out_path):
    """Generate a simple gradient icon as fallback."""
    W = H = 1024
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c1 = hex_to_rgb(idea['color_primary'])
    c2 = hex_to_rgb(idea['color_secondary'])

    # Rounded rectangle with gradient
    radius = 180
    for y in range(H):
        t = y / H
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Create rounded mask
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([40, 40, W-40, H-40], radius=radius, fill=255)

    result = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    result.paste(img, (0, 0), mask)

    # Add big first letter in the center
    letter = idea['name'][0].upper()
    try:
        font = ImageFont.truetype(FONT_BOLD, 500)
    except:
        font = ImageFont.load_default()

    result_draw = ImageDraw.Draw(result)
    bbox = result_draw.textbbox((0, 0), letter, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (W - tw) // 2 - bbox[0]
    ty = (H - th) // 2 - bbox[1]
    result_draw.text((tx, ty), letter, fill=(255, 255, 255, 230), font=font)

    result.save(out_path, 'PNG')
    return True


def generate_icons(idea):
    """Generate icon set (Grande.png, 16, 48, 128)."""
    icon_folder = os.path.join(ICONS_BASE, idea['cws_name'])
    os.makedirs(icon_folder, exist_ok=True)

    grande_path = os.path.join(icon_folder, 'Grande.png')

    # Try Pollinations first
    print(f"  Generating icon via Pollinations...", end=' ', flush=True)
    ok = download_icon_from_pollinations(idea, grande_path)

    if ok:
        # Remove white background
        img = Image.open(grande_path)
        img_no_bg = remove_white_bg(img)
        img_no_bg.save(grande_path, 'PNG')
        print("OK (AI)")
    else:
        print("Fallback...")
        generate_fallback_icon(idea, grande_path)
        print("OK (fallback)")

    # Resize to 16, 48, 128
    img = Image.open(grande_path)
    for size in [16, 48, 128]:
        resized = img.resize((size, size), Image.LANCZOS)
        resized.save(os.path.join(icon_folder, f'{size}.png'), 'PNG')

    return icon_folder


def copy_icons_to_extension(idea, ext_path):
    """Copy icon16/48/128 to extension's icons/ folder."""
    icon_folder = os.path.join(ICONS_BASE, idea['cws_name'])
    grande = os.path.join(icon_folder, 'Grande.png')

    if not os.path.exists(grande):
        return False

    img = Image.open(grande)
    icons_dir = os.path.join(ext_path, 'icons')
    os.makedirs(icons_dir, exist_ok=True)

    for size in [16, 48, 128]:
        resized = img.resize((size, size), Image.LANCZOS)
        resized.save(os.path.join(icons_dir, f'icon{size}.png'), 'PNG')
    return True


def generate_small_promo(idea, out_path):
    """Generate 440x280 small promo tile."""
    W, H = 440, 280
    c1 = hex_to_rgb(idea['color_primary'])
    c2 = hex_to_rgb(idea['color_secondary'])

    img = Image.new('RGB', (W, H))
    draw = ImageDraw.Draw(img)
    for x in range(W):
        t = x / W
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(x, 0), (x, H)], fill=(r, g, b))

    # Icon
    icon_path = os.path.join(ICONS_BASE, idea['cws_name'], 'Grande.png')
    if os.path.exists(icon_path):
        icon = Image.open(icon_path).convert('RGBA')
        icon = icon.resize((100, 100), Image.LANCZOS)
        img_rgba = img.convert('RGBA')
        temp = Image.new('RGBA', img_rgba.size, (0, 0, 0, 0))
        temp.paste(icon, (24, 30), icon)
        img = Image.alpha_composite(img_rgba, temp).convert('RGB')
        draw = ImageDraw.Draw(img)

    try:
        fn_name = ImageFont.truetype(FONT_BOLD, 26)
        fn_tag = ImageFont.truetype(FONT_REG, 15)
        fn_feat = ImageFont.truetype(FONT_REG, 13)
        fn_badge = ImageFont.truetype(FONT_BOLD, 14)
        fn_price = ImageFont.truetype(FONT_BOLD, 17)
    except:
        fn_name = fn_tag = fn_feat = fn_badge = fn_price = ImageFont.load_default()

    tx = 145
    draw.text((tx, 28), idea['name'], fill='white', font=fn_name)
    draw.text((tx, 60), idea['tagline'], fill=(255, 255, 255, 220), font=fn_tag)

    y = 100
    for feat in idea['free_features'][:3]:
        draw.text((tx, y), f"\u2713  {feat[:35]}", fill=(255, 255, 255, 240), font=fn_feat)
        y += 24

    # PRO badge
    draw.rounded_rectangle([W - 120, H - 48, W - 18, H - 18], radius=15, fill='white')
    draw.text((W - 108, H - 42), "PRO", fill=c1, font=fn_badge)
    draw.text((W - 72, H - 44), "\u20ac1.49", fill=c2, font=fn_price)

    img.save(out_path, 'JPEG', quality=95)


def generate_large_promo(idea, out_path):
    """Generate 1400x560 marquee promo."""
    W, H = 1400, 560
    c1 = hex_to_rgb(idea['color_primary'])
    c2 = hex_to_rgb(idea['color_secondary'])

    img = Image.new('RGB', (W, H))
    draw = ImageDraw.Draw(img)
    for x in range(W):
        t = x / W
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(x, 0), (x, H)], fill=(r, g, b))

    # Icon
    icon_path = os.path.join(ICONS_BASE, idea['cws_name'], 'Grande.png')
    if os.path.exists(icon_path):
        icon = Image.open(icon_path).convert('RGBA')
        icon = icon.resize((200, 200), Image.LANCZOS)
        img_rgba = img.convert('RGBA')
        temp = Image.new('RGBA', img_rgba.size, (0, 0, 0, 0))
        temp.paste(icon, (80, 100), icon)
        img = Image.alpha_composite(img_rgba, temp).convert('RGB')
        draw = ImageDraw.Draw(img)

    try:
        fn_hero = ImageFont.truetype(FONT_BOLD, 56)
        fn_sub = ImageFont.truetype(FONT_REG, 22)
        fn_name = ImageFont.truetype(FONT_BOLD, 22)
        fn_badge = ImageFont.truetype(FONT_BOLD, 20)
        fn_price = ImageFont.truetype(FONT_BOLD, 28)
    except:
        fn_hero = fn_sub = fn_name = fn_badge = fn_price = ImageFont.load_default()

    draw.text((80, 320), idea['name'], fill='white', font=fn_name)
    draw.text((80, 352), "Chrome Extension", fill=(255, 255, 255, 180), font=fn_sub)

    tx = 340
    draw.text((tx, 120), idea['tagline'], fill='white', font=fn_hero)

    # PRO badge
    bx, by = W - 230, 80
    draw.rounded_rectangle([bx, by, bx+180, by+50], radius=25, fill=(255, 255, 255, 240))
    draw.text((bx+20, by+13), "PRO", fill=c1, font=fn_badge)
    draw.text((bx+72, by+9), "\u20ac1.49", fill=c2, font=fn_price)

    img.save(out_path, 'JPEG', quality=95)


def generate_all_promos(idea):
    """Generate both promo images."""
    icon_folder = os.path.join(ICONS_BASE, idea['cws_name'])
    small = os.path.join(icon_folder, 'Imagem promocional pequena.jpg')
    large = os.path.join(icon_folder, 'Imagem promocional de letreiro.jpg')
    generate_small_promo(idea, small)
    generate_large_promo(idea, large)
    return small, large
