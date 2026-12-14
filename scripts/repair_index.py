#!/usr/bin/env python3
"""Rebuild Seoul Glow Guide index.html (and the archive) from the last intact revision.

Between 2026-12-11 01:33 (4d6301b) and the next commit the homepage lost its guide
grid, its `<!-- POSTS_START -->` markers and most of its cards, so the daily
generator raised "Missing unique post markers" and stopped publishing for three days.

This script rebuilds the page from that revision:
  * drops the stray `</title></head>` left at the end of the document
  * rebuilds the FAQ structured data from the visible FAQ accordion
  * rebuilds the guide card grid from the pages that exist (dedupe, no dead links)
  * rebuilds the "latest guides" list between the POSTS_START/POSTS_END markers
  * rebuilds the ItemList structured data

Run: python3 scripts/repair_index.py [<good-commit>]
"""
from html import escape, unescape
from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://jinyou1129-bit.github.io/seoul-glow-guide/'
BASE_COMMIT = sys.argv[1] if len(sys.argv) > 1 else '4d6301b'
INFRA = {'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html',
         'articles.html', 'glow-index.html', 'top-k-beauty-products.html'}
MARK_A, MARK_B = '<!-- POSTS_START -->', '<!-- POSTS_END -->'

CATEGORY = (
    ('suncare', ('sunscreen', 'sun-care', 'spf', 'sun-')),
    ('haircare', ('hair', 'scalp', 'shampoo')),
    ('bodycare', ('body', 'hand-cream', 'foot', 'sauna', 'deodorant', 'fragrance', 'perfume')),
    ('device', ('device', 'massager', 'led', 'roller')),
    ('tools', ('brush', 'sponge', 'puff', 'tweezers', 'curler', 'tools', 'mirror', 'cotton', 'headband',
               'wristband', 'pouch', 'bag', 'organizer')),
    ('makeup', ('makeup', 'lip', 'brow', 'lash', 'eye', 'blush', 'foundation', 'concealer', 'powder',
                'contour', 'highlighter', 'mascara', 'nail', 'polish', 'shadow', 'cushion')),
)
GRADIENTS = {
    'skincare': ('#e7f0ee', '#f7eee6', '#485a68'),
    'makeup': ('#f1e5f5', '#f5eee4', '#694454'),
    'suncare': ('#fdf3dd', '#eef4f8', '#7a5b2e'),
    'haircare': ('#efe7f6', '#f6efe6', '#5b4a6b'),
    'bodycare': ('#eaf3ea', '#f7efe6', '#4a5f4d'),
    'device': ('#e9eef7', '#f3eef7', '#3f4b63'),
    'tools': ('#f7eee6', '#eef2f6', '#6b5344'),
}


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True).stdout


def guide_pages():
    out = []
    for p in sorted(ROOT.glob('*.html')):
        if not p.is_file() or p.name in INFRA:
            continue
        head = p.read_text(encoding='utf-8', errors='ignore')[:3000]
        if 'noindex' in head or 'http-equiv="refresh"' in head:
            continue
        out.append(p.name)
    return out


def info(name):
    html = (ROOT / name).read_text(encoding='utf-8', errors='ignore')
    t = re.search(r'<title>(.*?)</title>', html, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', html)
    title = unescape(t.group(1)).strip() if t else name[:-5].replace('-', ' ').title()
    title = re.sub(r'\s*[|—–-]\s*Seoul Glow( Guide)?\s*$', '', title).strip()
    desc = unescape(d.group(1)).strip() if d else f'A Seoul shopping guide: {title}.'
    return title, desc


def category(name):
    low = name.lower()
    for cat, keys in CATEGORY:
        if any(k in low for k in keys):
            return cat
    return 'skincare'


def label(name):
    core = re.sub(r'^(seoul|korean|best-olive-young|best)-', '', name[:-5])
    core = re.sub(r'(-shopping|-traveler|-travel|-visitor)?-?guide(-\d{4})?$', '', core)
    words = [w for w in core.split('-') if w][:3]
    return ' '.join(words).upper() or 'SEOUL GUIDE'


def card(name):
    title, desc = info(name)
    cat = category(name)
    a, b, fg = GRADIENTS[cat]
    short = desc if len(desc) <= 150 else desc[:147].rsplit(' ', 1)[0] + '…'
    return ('<a class="card" data-guide-category="' + cat + '" href="' + name + '">'
            '<div class="card-img-wrapper" aria-hidden="true" style="min-height:190px;display:grid;'
            'place-items:center;background:linear-gradient(135deg,' + a + ',' + b + ');color:' + fg +
            ';font-weight:800;letter-spacing:.1em">' + escape(label(name)) + '</div>'
            '<span>' + cat.upper() + ' · SEOUL SHOPPING</span><h3>' + escape(title) + '</h3>'
            '<p>' + escape(short) + '</p><b>Read the guide &rarr;</b></a>')


def faq_jsonld(html):
    pairs = re.findall(r'<summary>(.*?)</summary>\s*<p>(.*?)</p>', html, re.S)
    if not pairs:
        return ''
    data = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': re.sub(r'\s+', ' ', unescape(q)).strip(),
             'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\s+', ' ', unescape(a)).strip()}}
            for q, a in pairs
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


def item_list_jsonld(pages):
    data = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebSite', 'name': 'Seoul Glow Guide', 'url': BASE, '@id': BASE + '#website'},
            {'@type': 'ItemList', '@id': BASE + '#guides', 'name': 'Seoul K-beauty shopping guides',
             'numberOfItems': len(pages), 'itemListOrder': 'https://schema.org/ItemListOrderDescending',
             'itemListElement': [
                 {'@type': 'ListItem', 'position': i + 1, 'name': info(n)[0], 'url': BASE + n}
                 for i, n in enumerate(pages)
             ]},
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


def post_entries():
    entries = []
    for path in sorted((ROOT / 'posts').glob('*.html'), reverse=True):
        m = re.search(r'<h1>(.*?)</h1>', path.read_text(encoding='utf-8'))
        if m:
            entries.append((path.name, unescape(m.group(1)).strip()))
    return entries


def main():
    pages = guide_pages()
    html = git('show', f'{BASE_COMMIT}:index.html')
    if not html.lstrip().lower().startswith('<!doctype'):
        raise SystemExit(f'{BASE_COMMIT}:index.html is not a full document')
    # 1. stray closing tags left at the end of the file
    html = re.sub(r'</html>\s*</title>\s*</head>\s*$', '</html>\n', html)
    if not html.rstrip().endswith('</html>'):
        raise SystemExit('unexpected document ending; inspect before rebuilding')

    # 2. rebuild the card grid
    grid_start = html.find('<div class="cards" id="glowGuideCards">')
    if grid_start == -1:
        raise SystemExit('no guide card grid in the base document')
    grid_open_end = grid_start + len('<div class="cards" id="glowGuideCards">')
    load_more = html.find('id="loadMoreGlowBtn"', grid_open_end)
    cards_end = html.rfind('</div>', grid_open_end, load_more) if load_more != -1 else -1
    if cards_end == -1:
        raise SystemExit('could not find the end of the card grid')
    segment = html[grid_open_end:cards_end]
    existing, seen = [], set()
    for block in re.findall(r'<a class="card".*?</a>', segment, re.S):
        m = re.search(r'href="(?:\./)?([^"]+\.html)"', block)
        if not m or m.group(1) in seen or not (ROOT / m.group(1)).is_file():
            continue
        if 'All Seoul Glow Guides' in block:      # archive card is appended last
            continue
        seen.add(m.group(1))
        existing.append(block)
    added = [n for n in pages if n not in seen]
    archive_card = ('<a class="card" data-guide-category="all" href="articles.html">'
                    '<div class="card-img-wrapper" aria-hidden="true" style="min-height:190px;display:grid;'
                    'place-items:center;background:linear-gradient(135deg,#f4e9ef,#eef1f6);color:#694454;'
                    'font-weight:800;letter-spacing:.1em">ALL GUIDES</div>'
                    '<span>THE ARCHIVE</span><h3>All Seoul Glow Guides</h3>'
                    '<p>Every checklist and guide on the site, newest first.</p>'
                    '<b>Browse all guides &rarr;</b></a>')
    new_cards = '\n' + '\n'.join([card(n) for n in added] + existing + [archive_card]) + '\n'
    html = html[:grid_open_end] + new_cards + html[cards_end:]

    # 2b. a <style> block written from a JS template kept literal \\n escapes
    def unescape_style(m):
        return '<style>' + m.group(1).replace('\\n', '\n') + '</style>'
    html = re.sub(r'<style>(.*?)</style>', unescape_style, html, flags=re.S)

    # 3. structured data: FAQ from the visible accordion, ItemList from the cards
    blocks = list(re.finditer(r'<script type="application/ld\+json">.*?</script>', html, re.S))
    fixed = []
    for m in blocks:
        body = m.group(0)
        try:
            json.loads(re.sub(r'^<script[^>]*>|</script>$', '', body, flags=re.S))
            fixed.append(body)
            continue
        except json.JSONDecodeError:
            pass
        # the broken block is the FAQ one: rebuild it from the FAQ section, else drop it
        replacement = faq_jsonld(html) if '"FAQPage"' in body[:400] else ''
        html = html.replace(body, replacement, 1)
    for m in list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)):
        try:
            data = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and any(x.get('@type') == 'ItemList' for x in data.get('@graph', [])):
            html = html.replace(m.group(0), item_list_jsonld(pages), 1)

    # 4. latest guides between the markers
    entries = post_entries()
    latest = '<ul>' + ''.join(f'<li><a href="posts/{n}">{escape(t)}</a> · {n[:-5]}</li>'
                              for n, t in entries[:5]) + '</ul>'
    if html.count(MARK_A) != 1 or html.count(MARK_B) != 1:
        raise SystemExit('base document lost the POSTS markers')
    before, tail = html.split(MARK_A, 1)
    _old, after = tail.split(MARK_B, 1)
    html = before + MARK_A + latest + MARK_B + after

    (ROOT / 'index.html').write_text(html, encoding='utf-8')
    print(f'index.html: {len(added)} new cards + {len(existing)} existing = {len(added) + len(existing)} guides')
    return len(pages)


if __name__ == '__main__':
    main()
