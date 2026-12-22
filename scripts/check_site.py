#!/usr/bin/env python3
"""Health check for Seoul Glow Guide. Exits 1 on anything that would break a page.

Checks
  * index.html is a complete document with the guide card grid and the
    <!-- POSTS_START --> / <!-- POSTS_END --> markers the daily generator needs
  * every card and internal link points to a page that exists
  * every root .html page is a complete document with a <title>
  * no `<name>.html/<name>.html` folders
  * sitemap.xml and rss.xml parse and their URLs exist
  * articles.html lists every guide

Run: python3 scripts/check_site.py
"""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SM = 'http://www.sitemaps.org/schemas/sitemap/0.9'
INFRA = {'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html', 'articles.html'}
SKIP = {'top-k-beauty-products.html', 'glow-index.html'}
problems = []


def fail(msg):
    problems.append(msg)


def main():
    pages = sorted(p.name for p in ROOT.glob('*.html') if p.is_file())
    guides = [n for n in pages if n not in INFRA and n not in SKIP]
    posts = sorted(p.name for p in (ROOT / 'posts').glob('*.html') if p.is_file())
    known = set(pages) | set(posts) | {f'posts/{n}' for n in posts} | INFRA

    for p in ROOT.iterdir():
        if p.is_dir() and p.name.endswith('.html') and not p.name.startswith('.'):
            fail(f'nested page folder: {p.name}/')

    index = (ROOT / 'index.html').read_text(encoding='utf-8')
    if not index.lstrip()[:15].lower().startswith('<!doctype'):
        fail('index.html does not start with <!doctype')
    for needle, label in (('</head>', 'head'), ('<header', 'header'), ('<footer', 'footer'), ('</html>', 'closing html')):
        if needle not in index:
            fail(f'index.html lost its {label}')
    if '<div class="cards" id="glowGuideCards">' not in index:
        fail('index.html has no guide card grid')
    if index.count('<!-- POSTS_START -->') != 1 or index.count('<!-- POSTS_END -->') != 1:
        fail('index.html is missing the unique POSTS_START/POSTS_END markers')
    cards = re.findall(r'<a class="card"[^>]*href="(?:\./)?([^"]+\.html)"', index)
    if len(cards) < 50:
        fail(f'index.html lists only {len(cards)} guides')
    seen = set()
    for name in cards:
        if name in seen:
            fail(f'index.html links {name} twice')
        seen.add(name)
        if name not in known:
            fail(f'index.html card points to a missing page: {name}')

    for name in pages:
        html = (ROOT / name).read_text(encoding='utf-8', errors='ignore')
        if name in SKIP:
            continue
        if not html.lstrip()[:15].lower().startswith('<!doctype'):
            fail(f'{name}: no <!doctype')
        if '<title>' not in html:
            fail(f'{name}: no <title>')
        if '</html>' not in html:
            fail(f'{name}: no closing </html>')
        for target in re.findall(r'href="(?:\./)?([a-zA-Z0-9\-]+\.html)(?:[#?][^"]*)?"', html):
            if target not in known:
                fail(f'{name}: link to missing page {target}')

    try:
        root = ET.parse(ROOT / 'sitemap.xml').getroot()
        locs = [e.text or '' for e in root.findall(f'.//{{{SM}}}loc')]
        if root.tag != f'{{{SM}}}urlset':
            fail('sitemap.xml root is not urlset')
        listed = {u.rsplit('/', 1)[-1] for u in locs}
        for u in locs:
            rel = u.split('seoul-glow-guide/', 1)[-1]
            if not rel.endswith('.html'):
                continue
            if not (ROOT / rel).is_file():
                fail(f'sitemap.xml lists a missing page: {u}')
        for name in pages:
            if name in SKIP or name == 'index.html':
                continue
            if name not in listed:
                fail(f'sitemap.xml is missing {name}')
        for post in sorted((ROOT / 'posts').glob('*.html')):
            if not post.is_file():
                continue
            if post.name not in listed:
                fail(f'sitemap.xml is missing posts/{post.name}')
    except ET.ParseError as exc:
        fail(f'sitemap.xml does not parse: {exc}')

    try:
        root = ET.parse(ROOT / 'rss.xml').getroot()
        items = root.findall('.//item')
        if not items:
            fail('rss.xml has no items')
        for link in (i.findtext('link') or '' for i in items):
            tail = link.rsplit('/', 1)[-1]
            if tail.endswith('.html') and tail not in known and tail != '':
                rel = link.split('seoul-glow-guide/', 1)[-1]
                if not (ROOT / rel).is_file():
                    fail(f'rss.xml links a missing page: {link}')
    except ET.ParseError as exc:
        fail(f'rss.xml does not parse: {exc}')

    archive = ROOT / 'articles.html'
    if not archive.is_file():
        fail('articles.html is missing')
    else:
        listed = set(re.findall(r'href="(?:\./)?([a-zA-Z0-9\-]+\.html)"', archive.read_text(encoding='utf-8')))
        missing = [g for g in guides if g not in listed]
        if missing:
            fail(f'articles.html is missing {len(missing)} guides, e.g. {missing[:3]}')

    if problems:
        print(f'{len(problems)} problem(s):')
        for p in problems:
            print('  -', p)
        return 1
    print(f'OK: {len(pages)} pages, {len(cards)} home cards, sitemap and rss valid')
    return 0


if __name__ == '__main__':
    sys.exit(main())
