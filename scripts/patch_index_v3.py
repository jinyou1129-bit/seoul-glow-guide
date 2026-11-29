#!/usr/bin/env python3
"""V3 homepage + archive patch for Seoul Glow (idempotent).

- adds the two new guide cards, concern metadata for the smart filter,
  a "Continue where you left off" rail and the v3 assets
- lists the new guides on articles.html

Run: python3 scripts/patch_index_v3.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index.html'
ARTICLES = ROOT / 'articles.html'
MARK = '<!-- v3:recent -->'

CONCERN = {
    'best-olive-young-moisturizing-creams-guide.html': 'dry',
    'best-olive-young-serums-and-ampoules-guide.html': 'dry',
    'best-olive-young-korean-sunscreens-guide.html': 'dull',
    'best-olive-young-cleansing-oils-and-balms-guide.html': 'oily',
    'best-olive-young-sheet-masks-guide.html': 'sensitive',
    'best-olive-young-toner-pads-guide.html': 'oily',
    'best-olive-young-lip-tints-and-makeup-guide.html': 'dull',
    'kpop-idol-skincare-and-makeup-guide.html': 'dull',
    'top-10-olive-young-skincare-must-buys.html': 'dry',
    'olive-young-tax-refund-and-shopping-guide.html': 'dull',
    'korean-skincare-flashcards.html': 'sensitive',
    'skincare-after-facial-treatment-guide.html': 'sensitive',
    'olive-young-sets-points-and-coupons-guide.html': 'dull',
}

NEW_CARDS = (
    '<a class="card featured-card" data-guide-category="skincare" data-v3-concern="sensitive" '
    'href="skincare-after-facial-treatment-guide.html">'
    '<div class="card-img-wrapper"><img class="card-img" '
    'src="https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?w=1400&amp;q=85" '
    'alt="Skincare products on a clean surface" loading="lazy" width="1200" height="800" decoding="async"></div>'
    '<span>THE CLINIC AFTERCARE EDIT</span>'
    '<h3>After a Facial or Laser in Seoul: Recovery Skincare</h3>'
    '<p>Your clinic sheet first: what to pause, a boring routine for the first week, sun care and when to call.</p>'
    '<b>Read the guide →</b></a>\n'
    '<a class="card featured-card" data-guide-category="skincare" data-v3-concern="dull" '
    'href="olive-young-sets-points-and-coupons-guide.html">'
    '<div class="card-img-wrapper"><img class="card-img" '
    'src="https://images.unsplash.com/photo-1598440947619-2c35fc9aa908?w=1400&amp;q=85" '
    'alt="Skincare shelves in a store" loading="lazy" width="1200" height="800" decoding="async"></div>'
    '<span>THE OLIVE YOUNG VALUE EDIT</span>'
    '<h3>Olive Young Sets, Points &amp; Coupons: How Deals Work</h3>'
    '<p>Sets, refills, 1+1, coupons and tax refund — plus the price-per-ml check that settles it.</p>'
    '<b>Read the guide →</b></a>\n'
)

RECENT = (
    MARK + '<section class="wrap v3-recent" data-v3-recent hidden aria-labelledby="v3-recent-title">'
    '<h2 class="v3-h2" id="v3-recent-title">Continue where you left off</h2>'
    '<p class="v3-note">Guides you opened recently on this device.</p></section>'
)


def main() -> None:
    html = INDEX.read_text(encoding='utf-8')

    # concern metadata on existing cards
    for slug, concern in CONCERN.items():
        for needle in (f'href="{slug}"', f'href="./{slug}"'):
            pos = html.find(needle)
            if pos == -1:
                continue
            i = html.rfind('<a class="card', 0, pos)
            if i == -1:
                break
            j = html.find('>', i)
            tag = html[i:j + 1]
            if 'data-v3-concern=' not in tag:
                html = html[:i] + tag.replace('<a class="card', f'<a class="card" data-v3-concern="{concern}"', 1) + html[j + 1:]
            break

    # new cards at the top of the grid
    if 'skincare-after-facial-treatment-guide.html"' not in html:
        anchor = '<div class="cards" id="glowGuideCards">'
        if anchor in html:
            html = html.replace(anchor, anchor + '\n' + NEW_CARDS, 1)

    # recent rail before the guides section
    if MARK not in html:
        anchor = '<section class="wrap" id="guides">'
        html = html.replace(anchor, RECENT + '\n' + anchor, 1)

    # assets
    if 'v3.css' not in html:
        html = re.sub(r'(<link rel="stylesheet" href="[^"]*style\.css[^"]*">)',
                      r'\1<link rel="stylesheet" href="./v3.css">', html, count=1)
    if 'v3.js' not in html:
        html = html.replace('</body>', '<script src="./v3.js" defer></script></body>', 1)

    INDEX.write_text(html, encoding='utf-8')

    # articles.html: add the two new guides to the archive list
    if ARTICLES.exists():
        art = ARTICLES.read_text(encoding='utf-8')
        if 'skincare-after-facial-treatment-guide.html' not in art:
            rows = (
                '<li><a href="./skincare-after-facial-treatment-guide.html">After a Facial or Laser in Seoul: '
                'Recovery Skincare</a> — clinic aftercare, a minimal routine and when to call.</li>'
                '<li><a href="./olive-young-sets-points-and-coupons-guide.html">Olive Young Sets, Points &amp; '
                'Coupons: How Deals Work</a> — price per ml, membership points, coupons and tax refund.</li>')
            m = re.search(r'(<ul[^>]*>)', art)
            if m:
                art = art[:m.end()] + rows + art[m.end():]
                ARTICLES.write_text(art, encoding='utf-8')
    print('glow index patched')


if __name__ == '__main__':
    main()
