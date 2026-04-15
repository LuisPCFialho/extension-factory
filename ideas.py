# -*- coding: utf-8 -*-
"""
Curated list of sellable Chrome extension ideas NOT yet in our portfolio.
Each idea has: slug, name, tagline, category, permissions, features, description, color.
"""

import json, os, random

# These are NEW ideas - none of them overlap with our existing 50 extensions
IDEAS = [
    {
        "slug": "youtube-chapter-jumper",
        "name": "YouTube Chapter Jumper",
        "cws_name": "YouTube Chapter Jumper",
        "tagline": "Jump between YouTube video chapters with one click",
        "category": "Produtividade",
        "permissions": ["storage", "activeTab", "scripting"],
        "host_permissions": ["https://*.youtube.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Chapter list sidebar", "One-click jump", "Keyboard shortcuts (J/K)", "Auto-generated chapters from description"],
        "pro_features": ["Save custom chapters", "Export chapters as timestamps", "Bookmark specific moments", "Share chapter links"],
        "color_primary": "#FF0000",
        "color_secondary": "#CC0000",
        "short_desc": "Navigate YouTube video chapters with a clean sidebar and one-click jumping.",
        "icon_concept": "Red play button with chapter marker lines",
    },
    {
        "slug": "github-pr-timer",
        "name": "GitHub PR Timer",
        "cws_name": "GitHub PR Timer",
        "tagline": "Track how long your PRs take to merge",
        "category": "Ferramentas para programadores",
        "permissions": ["storage", "activeTab", "scripting"],
        "host_permissions": ["https://github.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Show open PR age", "Highlight stale PRs", "Per-PR timing info", "Works on any GitHub repo"],
        "pro_features": ["Team PR analytics", "Average merge time chart", "Export stats as CSV", "Slack notifications"],
        "color_primary": "#24292e",
        "color_secondary": "#586069",
        "short_desc": "Display PR age and merge time statistics directly in GitHub.",
        "icon_concept": "GitHub octopus with a stopwatch",
    },
    {
        "slug": "stripe-receipt-saver",
        "name": "Stripe Receipt Saver",
        "cws_name": "Stripe Receipt Saver",
        "tagline": "Auto-save Stripe invoices to your Downloads folder",
        "category": "Produtividade",
        "permissions": ["storage", "activeTab", "scripting", "downloads"],
        "host_permissions": ["https://dashboard.stripe.com/*", "https://*.stripe.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["One-click PDF save", "Auto-rename with customer info", "Bulk download from list view", "Date-organized folders"],
        "pro_features": ["Auto-save on every new charge", "Custom filename templates", "CSV export of all receipts", "Monthly summary reports"],
        "color_primary": "#635BFF",
        "color_secondary": "#4A3FD8",
        "short_desc": "Quickly save Stripe invoices and receipts with auto-organized filenames.",
        "icon_concept": "Purple receipt with download arrow",
    },
    {
        "slug": "linkedin-jobs-filter",
        "name": "LinkedIn Jobs Filter+",
        "cws_name": "LinkedIn Jobs Filter Plus",
        "tagline": "Hide ghost jobs and reposted listings on LinkedIn",
        "category": "Produtividade",
        "permissions": ["storage", "activeTab", "scripting"],
        "host_permissions": ["https://*.linkedin.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Hide jobs older than X days", "Blacklist companies", "Hide reposted jobs", "Highlight easy-apply"],
        "pro_features": ["Salary estimates overlay", "Export filtered jobs", "Auto-detect ghost jobs via AI", "Custom filter rules"],
        "color_primary": "#0A66C2",
        "color_secondary": "#084482",
        "short_desc": "Advanced LinkedIn job filters to hide ghost jobs, reposts, and noise.",
        "icon_concept": "LinkedIn logo with filter funnel",
    },
    {
        "slug": "meeting-transcriber-lite",
        "name": "Meeting Transcriber Lite",
        "cws_name": "Meeting Transcriber Lite",
        "tagline": "Transcribe Google Meet calls using browser speech API",
        "category": "Produtividade",
        "permissions": ["storage", "activeTab", "scripting", "tabCapture"],
        "host_permissions": ["https://meet.google.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Real-time transcription", "Save transcript as .txt", "Speaker detection", "Works offline (browser API)"],
        "pro_features": ["Export as Word / PDF", "Auto-summary of meeting", "Action items extraction", "Send to Notion/Docs"],
        "color_primary": "#00897B",
        "color_secondary": "#00695C",
        "short_desc": "Transcribe Google Meet calls locally with zero cloud dependencies.",
        "icon_concept": "Microphone with text bubble",
    },
    {
        "slug": "gmail-email-scheduler",
        "name": "Gmail Later",
        "cws_name": "Gmail Later - Schedule Anywhere",
        "tagline": "Schedule emails from any Gmail draft",
        "category": "Produtividade",
        "permissions": ["storage", "activeTab", "scripting", "alarms", "notifications"],
        "host_permissions": ["https://mail.google.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Schedule send later", "Up to 3 scheduled emails", "Snooze incoming emails", "Desktop reminders"],
        "pro_features": ["Unlimited scheduled emails", "Recurring email templates", "Best time to send (AI)", "Follow-up reminders"],
        "color_primary": "#EA4335",
        "color_secondary": "#D33B2C",
        "short_desc": "Advanced email scheduling and snoozing for Gmail.",
        "icon_concept": "Red envelope with clock",
    },
    {
        "slug": "amazon-review-filter",
        "name": "Review Filter Pro",
        "cws_name": "Review Filter Pro - Amazon Fake Detector",
        "tagline": "Filter out suspicious reviews on Amazon",
        "category": "Compras",
        "permissions": ["storage", "activeTab", "scripting"],
        "host_permissions": ["https://*.amazon.com/*", "https://*.amazon.es/*", "https://*.amazon.fr/*", "https://*.amazon.de/*", "https://*.amazon.co.uk/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Detect suspicious patterns", "Filter by verified purchase", "Hide low-quality reviews", "Adjusted rating display"],
        "pro_features": ["Advanced fake-detection algorithm", "Competitor comparison", "Review trend over time", "Bulk product analysis"],
        "color_primary": "#FF9900",
        "color_secondary": "#E88B00",
        "short_desc": "Identify and filter suspicious Amazon reviews for smarter shopping decisions.",
        "icon_concept": "Amazon box with magnifying glass and checkmark",
    },
    {
        "slug": "browser-tab-sleeper",
        "name": "Tab Sleeper",
        "cws_name": "Tab Sleeper - Memory Saver",
        "tagline": "Auto-suspend inactive tabs to save RAM",
        "category": "Produtividade",
        "permissions": ["storage", "tabs", "alarms"],
        "host_permissions": ["https://api.lemonsqueezy.com/*"],
        "free_features": ["Auto-suspend after X minutes", "Whitelist specific sites", "Memory usage stats", "One-click wake up"],
        "pro_features": ["Custom sleep rules per domain", "Scheduled hibernation", "Group-based suspension", "Detailed RAM savings report"],
        "color_primary": "#7B1FA2",
        "color_secondary": "#4A148C",
        "short_desc": "Automatically hibernate unused browser tabs to reclaim RAM.",
        "icon_concept": "Purple zzz cloud over a browser tab",
    },
    {
        "slug": "stack-overflow-companion",
        "name": "StackOverflow Companion",
        "cws_name": "StackOverflow Companion",
        "tagline": "Better navigation and bookmarking for Stack Overflow",
        "category": "Ferramentas para programadores",
        "permissions": ["storage", "activeTab", "scripting"],
        "host_permissions": ["https://stackoverflow.com/*", "https://*.stackexchange.com/*", "https://api.lemonsqueezy.com/*"],
        "free_features": ["Highlight accepted answers", "Bookmark questions", "Up to 20 bookmarks", "Hide duplicate questions"],
        "pro_features": ["Unlimited bookmarks", "Organize bookmarks into folders", "Export bookmarks as Markdown", "Daily digest email"],
        "color_primary": "#F48024",
        "color_secondary": "#DB7014",
        "short_desc": "Bookmark, organize, and annotate Stack Overflow answers.",
        "icon_concept": "Orange stack of cards with bookmark",
    },
    {
        "slug": "invoice-ninja-free",
        "name": "Quick Invoice",
        "cws_name": "Quick Invoice - Freelancer Invoicing",
        "tagline": "Send invoices from the Chrome toolbar",
        "category": "Produtividade",
        "permissions": ["storage", "downloads"],
        "host_permissions": ["https://api.lemonsqueezy.com/*"],
        "free_features": ["Create professional invoices", "Save up to 3 client profiles", "Download as PDF", "Multiple currencies"],
        "pro_features": ["Unlimited clients", "Recurring invoices", "Auto-generated invoice numbers", "Custom branding/logo"],
        "color_primary": "#2E7D32",
        "color_secondary": "#1B5E20",
        "short_desc": "Fast and simple invoice generator for freelancers.",
        "icon_concept": "Green invoice paper with dollar sign",
    },
]


def pick_random_idea(used_slugs=None):
    """Pick a random unused idea."""
    used = set(used_slugs or [])
    available = [i for i in IDEAS if i['slug'] not in used]
    if not available:
        return None
    return random.choice(available)


def get_used_ideas():
    """Get list of already-created extension slugs."""
    tracker = r'C:\Apps\ExtensionFactory\.used_ideas.json'
    if os.path.exists(tracker):
        with open(tracker, 'r') as f:
            return json.load(f)
    return []


def mark_used(slug):
    """Mark an idea as used."""
    tracker = r'C:\Apps\ExtensionFactory\.used_ideas.json'
    used = get_used_ideas()
    if slug not in used:
        used.append(slug)
    with open(tracker, 'w') as f:
        json.dump(used, f, indent=2)


if __name__ == "__main__":
    idea = pick_random_idea(get_used_ideas())
    if idea:
        print(f"Picked: {idea['name']} ({idea['slug']})")
        print(json.dumps(idea, indent=2, ensure_ascii=False))
    else:
        print("All ideas used!")
