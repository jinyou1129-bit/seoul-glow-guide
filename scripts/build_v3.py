#!/usr/bin/env python3
"""V3 layer for Seoul Glow: quick takeaways, at-a-glance facts and a saved checklist.

Idempotent (marker blocks are rebuilt) and safe for the daily generator: pages it
does not know get a summary built only from their own text.

Run: python3 scripts/build_v3.py
"""
from html import escape
from pathlib import Path
import re

import v3_data

ROOT = Path(__file__).resolve().parent.parent
SKIP = {'index.html', 'about.html', 'contact.html', 'privacy.html', 'articles.html',
        'top-k-beauty-products.html'}
START_T, END_T = '<!-- v3:takeaways:start -->', '<!-- v3:takeaways:end -->'
START_C, END_C = '<!-- v3:checklist:start -->', '<!-- v3:checklist:end -->'


def strip(page, start, end):
    while start in page:
        i = page.index(start)
        j = page.index(end, i) + len(end)
        page = page[:i] + page[j:]
    return page


def takeaways(slug, d):
    lis = ''.join(f'<li>{escape(x)}</li>' for x in d['takeaways'])
    rows = ''.join(
        f'<div><dt>{k}</dt><dd>{escape(d[key])}</dd></div>'
        for k, key in (('Best for', 'best'), ('Routine slot', 'slot'),
                       ('Look for it', 'where'), ('Price band', 'budget')))
    return (
        f'{START_T}<section class="v3-takeaways" aria-labelledby="v3-takeaways-{slug}">'
        '<p class="v3-kicker">Quick takeaways</p>'
        f'<h2 id="v3-takeaways-{slug}" class="v3-h2">The short version</h2>'
        f'<ul class="v3-takeaway-list">{lis}</ul>'
        f'<dl class="v3-glance">{rows}</dl>'
        '<p class="v3-note">Price bands are indicative shopping estimates, not live quotes — '
        'stock, sizes and promotions vary by branch and date.</p>'
        f'</section>{END_T}')


def checklist(slug, d):
    lis = ''.join(
        f'<li><label><input type="checkbox" data-check="{i}"> <span>{escape(x)}</span></label></li>'
        for i, x in enumerate(d['items'], 1))
    return (
        f'{START_C}<section class="v3-checklist" data-v3-checklist="{slug}" '
        f'aria-labelledby="v3-check-{slug}">'
        f'<h2 id="v3-check-{slug}" class="v3-h2">Before you shop: quick checklist</h2>'
        '<p class="v3-check-intro">Tick these off as you plan. Your ticks stay in this browser only.</p>'
        f'<ul class="v3-check-list">{lis}</ul>'
        '<div class="v3-check-foot">'
        f'<p class="v3-check-status" role="status" aria-live="polite">0 of {len(d["items"])} done</p>'
        '<button type="button" class="v3-check-reset">Reset checklist</button>'
        f'</div></section>{END_C}')


def insert_top(page, block):
    m = re.search(r'</h1>', page)
    if not m:
        return page, False
    tail = page[m.end():m.end() + 900]
    p = tail.find('</p>')
    if 0 <= p:
        cut = m.end() + p + 4
        return page[:cut] + block + page[cut:], True
    return page[:m.end()] + block + page[m.end():], True


def insert_before(page, anchor, block):
    i = page.find(anchor)
    if i != -1:
        return page[:i] + block + page[i:], True
    return page, False


def add_assets(page):
    if 'v3.css' not in page:
        page = re.sub(r'(<link rel="stylesheet" href="[^"]*style\.css[^"]*">)',
                      r'\1<link rel="stylesheet" href="./v3.css">', page, count=1)
        if 'v3.css' not in page:
            page = page.replace('</head>', '<link rel="stylesheet" href="./v3.css"></head>', 1)
    if 'v3.js' not in page:
        page = page.replace('</body>', '<script src="./v3.js" defer></script></body>', 1)
    return page


def fallback(page):
    body = page[page.find('<h1'):page.find('</main>')]
    first = re.search(r'<p[^>]*>(.*?)</p>', body, re.S)
    text = re.sub(r'<[^>]+>', '', first.group(1)).strip() if first else ''
    items = [re.sub(r'<[^>]+>', '', x).strip()
             for x in re.findall(r'<li[^>]*>(.*?)</li>', body, re.S)][:2]
    bullets = ([text] if text else []) + [i for i in items if i][:2]
    while len(bullets) < 3:
        bullets.append('Check the current label and price in store before buying.')
    return {'takeaways': bullets[:3], 'best': 'See the guide', 'slot': 'See the guide',
            'where': 'Olive Young branches in Seoul', 'budget': 'Check in store',
            'items': ['Check the current label in store', 'Note the Korean product name',
                      'Set a budget before you shop']}


def apply_page(path, slug, d):
    page = path.read_text(encoding='utf-8')
    page = strip(strip(page, START_T, END_T), START_C, END_C)
    page, ok_t = insert_top(page, takeaways(slug, d))
    page, ok_c = insert_before(page, '<!-- engage:start -->', checklist(slug, d))
    if not ok_c:
        page, ok_c = insert_before(page, '<!-- seo:related -->', checklist(slug, d))
    if not ok_c:
        page, ok_c = insert_before(page, '</main>', checklist(slug, d))
    page = add_assets(page)
    path.write_text(page, encoding='utf-8')
    return ok_t, ok_c


def main():
    done = []
    for slug, d in v3_data.PAGES.items():
        path = ROOT / f'{slug}.html'
        if not path.exists():
            continue
        ok_t, ok_c = apply_page(path, slug, d)
        done.append(f'{slug} (top:{ok_t} checklist:{ok_c})')
    for path in sorted(ROOT.glob('*.html')):
        if not path.is_file() or path.name in SKIP or path.stem in v3_data.PAGES:
            continue
        text = path.read_text(encoding='utf-8')
        if '<h1' not in text or '</main>' not in text:
            continue
        ok_t, ok_c = apply_page(path, path.stem, fallback(text))
        done.append(f'{path.stem} (auto: top:{ok_t} checklist:{ok_c})')
    print(f'glow v3: {len(done)} pages')
    for line in done:
        print('  -', line)


if __name__ == '__main__':
    main()
