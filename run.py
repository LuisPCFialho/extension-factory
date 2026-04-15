# -*- coding: utf-8 -*-
"""
ExtensionFactory - End-to-end Chrome extension creation & publishing.

Usage:
    python run.py                    # Create a random new extension
    python run.py <slug>             # Create a specific idea
    python run.py --list             # List available ideas

Prerequisites:
    - Chrome running with --remote-debugging-port=9222
    - User logged into Chrome Web Store developer console
    - User logged into LemonSqueezy (optional - needed for product creation)
    - CWS OAuth tokens in C:\\Apps\\Extensões\\.cws_tokens.json
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')

from ideas import IDEAS, pick_random_idea, get_used_ideas, mark_used
from code_generator import generate_extension
from asset_generator import generate_icons, copy_icons_to_extension, generate_all_promos
from screenshot_taker import take_popup_screenshot, generate_pro_screenshot
from publisher import (
    build_zip, upload_to_cws, create_landing_page,
    create_lemon_product_selenium, update_ext_checkout_url,
    fill_cws_listing
)


def run(idea=None):
    """Run the full pipeline for one extension."""
    if not idea:
        used = get_used_ideas()
        idea = pick_random_idea(used)
        if not idea:
            print("All ideas used! Add more to ideas.py")
            return

    print(f"\n{'='*60}")
    print(f"  CREATING: {idea['name']}")
    print(f"  Slug: {idea['slug']}")
    print(f"  Tagline: {idea['tagline']}")
    print(f"{'='*60}\n")

    # Step 1: Generate extension code
    print("[1/9] Generating extension code...")
    ext_path = generate_extension(idea)
    print(f"      OK - {ext_path}")

    # Step 2: Generate icons
    print("[2/9] Generating icons...")
    generate_icons(idea)
    copy_icons_to_extension(idea, ext_path)
    print(f"      OK")

    # Step 3: Generate promo images
    print("[3/9] Generating promo images (440x280 + 1400x560)...")
    generate_all_promos(idea)
    print(f"      OK")

    # Step 4: Take popup screenshot
    print("[4/9] Taking popup screenshot via Playwright...")
    ok = take_popup_screenshot(idea)
    if ok:
        generate_pro_screenshot(idea)
        print(f"      OK")
    else:
        print(f"      WARN - screenshot failed")

    # Step 5: Create landing page + privacy policy
    print("[5/9] Creating landing page + privacy policy on GitHub Pages...")
    create_landing_page(idea)
    print(f"      OK")

    # Step 6: Build ZIP + upload to Chrome Web Store
    print("[6/9] Building ZIP & uploading to CWS...")
    zip_path, cws_item_id = None, None
    try:
        zip_path = build_zip(idea)
        print(f"      ZIP: {os.path.getsize(zip_path)/1024:.1f} KB")
        cws_item_id = upload_to_cws(zip_path)
        if cws_item_id:
            print(f"      CWS item ID: {cws_item_id}")
        else:
            print(f"      WARN - CWS upload failed")
    except Exception as e:
        print(f"      ERROR: {e}")

    # Step 7: Create LemonSqueezy product (needs browser)
    print("[7/9] Creating LemonSqueezy product (via browser)...")
    ls_product_id = None
    try:
        ls_product_id = create_lemon_product_selenium(idea)
        if ls_product_id:
            print(f"      LS product ID: {ls_product_id}")
            # Note: would need to wait for product creation to get buy_now_url via API
            # For now, use a placeholder - user can update manually
        else:
            print(f"      WARN - LS product creation failed (check Chrome login)")
    except Exception as e:
        print(f"      ERROR: {e}")

    # Step 8: Rebuild ZIP with correct checkout URL (if LS product created)
    # (skipped if no LS product)

    # Step 9: Fill CWS store listing + privacy
    if cws_item_id:
        print("[9/9] Filling CWS store listing + privacy fields...")
        try:
            fill_cws_listing(idea, cws_item_id)
            print(f"      OK")
        except Exception as e:
            print(f"      ERROR: {e}")
    else:
        print("[9/9] SKIP - no CWS item ID")

    # Mark as used
    mark_used(idea['slug'])

    print(f"\n{'='*60}")
    print(f"  DONE!")
    print(f"  Extension: {idea['name']}")
    print(f"  CWS item: {cws_item_id or 'FAILED'}")
    print(f"  LS product: {ls_product_id or 'FAILED'}")
    print(f"  Status: Draft on CWS (review & publish manually)")
    print(f"{'='*60}\n")


def main():
    args = sys.argv[1:]

    if '--list' in args:
        print("Available ideas:")
        used = set(get_used_ideas())
        for idea in IDEAS:
            status = "[USED]" if idea['slug'] in used else "[NEW] "
            print(f"  {status} {idea['slug']:35} - {idea['name']}")
        return

    if args and not args[0].startswith('-'):
        slug = args[0]
        idea = next((i for i in IDEAS if i['slug'] == slug), None)
        if not idea:
            print(f"Idea '{slug}' not found. Use --list to see options.")
            return
        run(idea)
    else:
        run()


if __name__ == "__main__":
    main()
