#!/usr/bin/env python3
"""Seoul Glow 전 페이지 검색 노출 보강 (멱등).

  1) <img>에 width/height·loading/decoding 기본값 (CLS·LCP)
  2) 홈 ItemList를 실제 가이드 카드 전체로 교체
  3) 푸터에 패밀리 사이트(Seoul Bites·스타핏픽) 링크 추가
  4) <head>에 RSS 발견 링크 추가
  5) 60자를 넘는 <title>을 줄인다

실행: python3 scripts/improve_seo.py
"""
from html import escape as esc, unescape
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://jinyou1129-bit.github.io/seoul-glow-guide/'
SKIP = {'top-k-beauty-products.html'}
MARK_IL = '<!-- seo:itemlist -->'
MARK_FAM = '<!-- seo:family -->'
FAMILY = (MARK_FAM +
          '<p class="foot-links" style="margin-top:.6rem">More from us: '
          '<a href="https://jinyou1129-bit.github.io/seoul-bites-guide/">Seoul Bites — Seoul food guide</a> · '
          '<a href="https://starfitpick.netlify.app/">Star Fit Pick — K-celebrity outfit lookbook (Korean)</a></p>')
FAMILY_RE = re.compile(r'<!-- seo:family -->.*?</p>', re.S)
IL_RE = re.compile(r'<!-- seo:itemlist -->\s*<script type="application/ld\+json">.*?</script>\s*', re.S)

TITLE_MAX = 60
NON_ARTICLE = {'index.html', 'about.html', 'contact.html', 'privacy.html', 'articles.html'}
TITLE_OVERRIDE = {
    'kpop-idol-skincare-and-makeup-guide.html': 'K-Pop Idol Skincare & Makeup at Olive Young',
}


def short_title(t):
    t = re.sub(r'\s*[|—–-]\s*Seoul Glow Guide\s*$', '', t).strip()
    if len(t) <= TITLE_MAX or len(t) < 30:
        return t
    for sep in (': ', ' — ', ' – ', ' | ', ' - ', ' ('):
        i = t.rfind(sep, 0, TITLE_MAX + 1)
        if i >= 30:
            return t[:i].rstrip(' ,;:·—–-')
    return t


def fix_images(html):
    def repl(m):
        tag = m.group(0)
        add = ''
        if 'width=' not in tag and 'height=' not in tag:
            add += ' width="1200" height="800"'
        if 'loading=' not in tag:
            add += ' loading="lazy"'
        if 'decoding=' not in tag:
            add += ' decoding="async"'
        if not add:
            return tag
        return tag[:-1].rstrip() + add + '>'
    return re.sub(r'<img\b[^>]*>', repl, html)


def item_list(name, html):
    if name != 'index.html':
        return html
    names = {}
    for m in re.finditer(r'<a class="card[^"]*"[^>]*href="([a-z0-9-]+\.html)"[^>]*>.*?<h3>(.*?)</h3>', html, re.S):
        names[m.group(1)] = re.sub(r'<[^>]+>', '', m.group(2)).strip()
    if not names:
        return html
    ld = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebSite', 'name': 'Seoul Glow Guide', 'url': BASE, '@id': BASE + '#website'},
            {
                '@type': 'ItemList',
                '@id': BASE + '#guides',
                'name': 'Seoul Glow K-beauty guides',
                'numberOfItems': len(names),
                'itemListOrder': 'https://schema.org/ItemListOrderAscending',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': i + 1, 'name': n, 'url': BASE + h}
                    for i, (h, n) in enumerate(names.items())
                ],
            },
        ],
    }
    block = MARK_IL + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'

    def repl(m):
        try:
            j = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        txt = json.dumps(j, ensure_ascii=False)
        return block if ('"WebSite"' in txt and '"ItemList"' in txt) else m.group(0)
    html = IL_RE.sub('', html)
    replaced = [False]

    def repl_tracked(m):
        out = repl(m)
        if out != m.group(0):
            replaced[0] = True
        return out
    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', repl_tracked, html, flags=re.S)
    if not replaced[0]:
        html = html.replace('</head>', block + '</head>', 1)
    return html


def family(html, prefix):
    if 'seoul-bites-guide' in html:
        return FAMILY_RE.sub(FAMILY, html)
    idx = html.rfind('</footer>')
    if idx == -1:
        return html
    return html[:idx] + FAMILY + '\n' + html[idx:]


def rss_link(html):
    if 'application/rss+xml' in html:
        return html
    tag = ('<link rel="alternate" type="application/rss+xml" title="Seoul Glow Guide RSS" '
           f'href="{BASE}rss.xml">')
    return html.replace('</head>', tag + '</head>', 1)


def title_shorten(html, name):
    if name.split('/')[-1] in NON_ARTICLE:
        return html, None
    m = re.search(r'<title>(.*?)</title>', html, re.S)
    if not m:
        return html, None
    old = unescape(m.group(1))
    new = TITLE_OVERRIDE.get(name.split('/')[-1]) or short_title(old)
    if new == old:
        return html, None
    html = html[:m.start(1)] + esc(new, quote=False) + html[m.end(1):]
    for pat in (r'(<meta property="og:title" content=")[^"]*(")',
                r'(<meta name="twitter:title" content=")[^"]*(")'):
        html = re.sub(pat, lambda mm: mm.group(1) + esc(new, quote=True) + mm.group(2), html, count=1)
    return html, (old, new)


def main():
    changed, retitled = 0, []
    paths = ([p for p in sorted(ROOT.glob('*.html')) if p.is_file()]
             + [p for p in sorted((ROOT / 'posts').glob('*.html')) if p.is_file()])
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        if rel.split('/')[-1] in SKIP:
            continue
        prefix = '../' if '/' in rel else './'
        html = orig = path.read_text(encoding='utf-8')
        html = fix_images(html)
        html = item_list(rel.split('/')[-1], html)
        html = family(html, prefix)
        html = rss_link(html)
        html, t = title_shorten(html, rel)
        if t:
            retitled.append((rel, len(t[0]), len(t[1]), t[1]))
        if html != orig:
            path.write_text(html, encoding='utf-8')
            changed += 1
    print(f'updated {changed} pages')
    for r in retitled:
        print('title:', r[0], r[1], '->', r[2], '|', r[3])


if __name__ == '__main__':
    sys.exit(main())
