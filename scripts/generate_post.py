#!/usr/bin/env python3
"""Publish one short shopping checklist per day and refresh the archive pages.

Kept deliberately small: the generator only touches posts/*.html, articles.html,
the latest-guides block in index.html and sitemap.xml.
"""
from datetime import datetime, timezone
from html import escape, unescape
from pathlib import Path
import importlib
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from add_seo_meta import DEFAULT_IMAGE, head_tags, patch  # noqa: E402

BASE = 'https://jinyou1129-bit.github.io/seoul-glow-guide/'
TOPICS = [
    ('Hydrating serum', 'Check the texture and full ingredient list.'),
    ('Gentle cleanser', 'Compare size, texture and directions.'),
    ('Sunscreen', 'Check SPF, broad-spectrum labeling and directions on the package.'),
    ('Cleansing oil', 'Check directions and whether the format fits your routine.'),
    ('Moisturizer', 'Compare textures and ingredients.'),
    ('Toner', 'Compare fragrance and ingredient lists.'),
    ('Lip care', 'Check the ingredient list for known irritants.'),
    ('Sheet mask', 'Read instructions and ingredient list.'),
    ('Exfoliant', 'Follow instructions and avoid introducing too many new products at once.'),
    ('Ampoule', 'Compare ingredients, size and price.'),
]

NAV = ('<nav><a href="{p}index.html#guides">Guides</a><a href="{p}articles.html">All guides</a>'
       '<a href="{p}about.html">About</a><a href="{p}contact.html">Contact</a></nav>')
FOOT = ('<footer><div class="wrap"><p class="foot-links"><a href="{p}index.html">Home</a> · '
        '<a href="{p}articles.html">All guides</a> · <a href="{p}about.html">About</a> · '
        '<a href="{p}contact.html">Contact</a> · <a href="{p}privacy.html">Privacy Policy</a></p>'
        '<p>✿ Seoul Glow Guide · Independent traveler resource. Not affiliated with Olive Young. '
        'Information can change; confirm details with official sources.</p></div></footer>')


def render_post(day, heading, tip):
    rel = f'posts/{day.isoformat()}.html'
    title = f'{heading} | Seoul Glow Guide'
    description = (f'A Seoul shopping checklist for {heading.split(":")[0].lower()}: what to compare in store, '
                   'how to read the label and when to ask about a tax refund.')
    body = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
{head_tags(rel, title, description, DEFAULT_IMAGE)}
<link rel="stylesheet" href="../style.css?v=20261120c">
</head>
<body>
<header><div class="nav wrap"><a class="brand" href="../">✿ Seoul Glow Guide</a>{NAV.format(p='../')}</div></header>
<main class="wrap">
<article class="article">
<p class="eyebrow">AUTOMATED SHOPPING CHECKLIST · {day}</p>
<h1>{escape(heading)}</h1>
<p>This is a template-generated checklist, not a firsthand product review. Product availability, formulas and prices may change.</p>
<h2>In store</h2>
<p>{escape(tip)}</p>
<ol>
<li>Set a budget and compare price per unit.</li>
<li>Read the exact product label, ingredients and instructions. Ask staff if unsure.</li>
<li>Patch-test new products and stop using them if irritation occurs.</li>
<li>Bring your passport and ask staff about current tax-refund eligibility before paying.</li>
</ol>
<p>For current selection check <a href="https://global.oliveyoung.com/">Olive Young Global</a>. For tax rules consult <a href="https://www.customs.go.kr/english/main.do">Korea Customs Service</a>.</p>
<p><a href="../articles.html">All guides</a></p>
</article>
</main>
{FOOT.format(p='../')}
<script src="../engage.js" defer></script>
</body>
</html>
"""
    return rel, body


def render_archive(entries, guides):
    title = 'All guides | Seoul Glow Guide'
    description = ('Every Seoul Glow Guide checklist in one place: Olive Young shopping, tax refund steps, '
                   'K-beauty picks and Korean shopping phrases for visitors.')
    body = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
{head_tags('articles.html', title, description, DEFAULT_IMAGE)}
<link rel="stylesheet" href="style.css?v=20261120c">
</head>
<body>
<header><div class="nav wrap"><a class="brand" href="./">✿ Seoul Glow Guide</a>{NAV.format(p='./')}</div></header>
<main class="wrap">
<article class="article">
<p class="eyebrow">THE ARCHIVE</p>
<h1>All guides</h1>
<p>Automated shopping checklists and editorial guides. Check the shelf label and ingredients before buying.</p>
<h2>Daily shopping checklists</h2>
<ul>
{''.join(f'<li><a href="posts/{name}">{title_text}</a> · {name[:-5]}</li>' for name, title_text in entries)}
</ul>
<h2>Seoul K-beauty guides ({len(guides)})</h2>
<ul>
{''.join(f'<li><a href="{name}">{title_text}</a></li>' for name, title_text in guides)}
</ul>
<p><a href="./index.html#guides">Back to the guides →</a></p>
</article>
</main>
{FOOT.format(p='./')}
<script src="./engage.js" defer></script>
</body>
</html>
"""
    return body


def guide_entries():
    """Every seasonal guide in the repository root, newest first, for the archive page."""
    skip = {'index.html', 'about.html', 'advertise.html', 'contact.html', 'privacy.html',
            'articles.html', 'glow-index.html', 'top-k-beauty-products.html'}
    out = []
    for path in sorted(ROOT.glob('*.html'), reverse=True):
        if not path.is_file() or path.name in skip:
            continue
        match = re.search(r'<title>(.*?)</title>', path.read_text(encoding='utf-8'), re.S)
        if not match:
            continue
        title = unescape(match.group(1))
        title = re.sub(r'\s*[|—–-]\s*Seoul Glow( Guide)?\s*$', '', title).strip()
        out.append((path.name, title))
    return out


def document_ok(html):
    """Is this index.html a complete page, not the external publisher's truncated fragment?"""
    return (html.lstrip()[:15].lower().startswith('<!doctype')
            and html.count('<!-- POSTS_START -->') == 1
            and html.count('<!-- POSTS_END -->') == 1
            and '</html>' in html and '<footer' in html and '<header' in html
            and '<div class="cards" id="glowGuideCards">' in html)


def home_complete(html):
    """document_ok plus a card for every guide page on disk.

    The hourly external publisher adds new guide pages and appends a small script to
    index.html for the card. When that script lands after </html> (or the page was
    written as a fragment), the grid misses guides, so a rebuild is due.
    """
    if not document_ok(html):
        return False
    import repair_index
    for name in repair_index.guide_pages():
        if f'href="{name}"' not in html:
            return False
    return True


def strip_after_html(html):
    """Drop whatever the external publisher appended after the document's </html>."""
    end = html.find('</html>')
    if end == -1:
        return html, False
    keep = html[:end + len('</html>')]
    if html[end + len('</html>'):].strip():
        return keep.rstrip() + '\n', True
    return html, False


def heal_homepage(path):
    """Rebuild a truncated index.html instead of failing the daily publish.

    An external publisher with the account's GitHub token rewrites the homepage from its
    own copy now and then, leaving a fragment with no guide card grid and no
    <!-- POSTS_START -->/<!-- POSTS_END --> markers; that made the 2026-12-17 scheduled
    run die with "Missing unique post markers in index.html". The stored base document
    (scripts/index_base.html) plus every existing guide page is enough to put the page
    back together, then the normal latest-guides update continues.
    """
    html = path.read_text(encoding='utf-8')
    if not home_complete(html):
        import repair_index
        fixed = repair_index.rebuild()
        if not document_ok(fixed):
            raise ValueError('could not rebuild index.html into a complete page with post markers')
        verify_document(fixed)
        path.write_text(fixed, encoding='utf-8')
        print('Healed index.html: rebuilt the page from scripts/index_base.html,', len(fixed), 'bytes')
        return fixed
    trimmed, cut = strip_after_html(html)
    if cut:
        verify_document(trimmed)
        path.write_text(trimmed, encoding='utf-8')
        print('Trimmed content appended after </html> in index.html')
        return trimmed
    return html


def verify_document(html):
    if not html.lstrip()[:15].lower().startswith('<!doctype'):
        raise ValueError('index.html does not start with <!doctype; refusing to publish')
    for needle in ('</head>', '<header', '<footer', '</html>', '<div class="cards"'):
        if needle not in html:
            raise ValueError('index.html lost its ' + needle + ' block; refusing to publish')


def post_files():
    """post files only: an external publisher sometimes leaves `name.html/name.html` folders,
    and reading one of those as a file is what stopped the daily publish for five days."""
    return [p for p in (ROOT / 'posts').glob('*.html') if p.is_file()]


def flatten_nested():
    """Turn `name.html/...` folders back into pages before anything reads the site.

    The external publisher sometimes writes a page as a folder: `name.html/name.html`
    (fixed on the 2026-12-20..22 runs) and also `folder.html/other-name.html` (the
    `seoul-lip-makeup-removal-shopping-guide.html/` leftover that kept every daily run
    red from 2026-12-21 because its inner file has a different name). Move each inner
    page out to the folder's parent where the site serves it. If a complete page with
    that name already exists there, the folder is a stray duplicate: drop it.
    """
    for path in sorted([p for p in ROOT.rglob('*.html') if p.is_dir() and '.git' not in p.parts]):
        if not path.exists():
            continue
        inner = [p for p in sorted(path.rglob('*.html')) if p.is_file()]
        if not inner:
            shutil.rmtree(path)
            print('Removed empty page folder:', path)
            continue
        dest_dir = path.parent
        temp = dest_dir / (path.name + '.tmpdir')
        path.rename(temp)
        for src in [p for p in sorted(temp.rglob('*.html')) if p.is_file()]:
            dest = dest_dir / src.name
            text = src.read_text(encoding='utf-8', errors='ignore')
            if dest.is_file():
                live = dest.read_text(encoding='utf-8', errors='ignore')
                if '</html>' in live and '<title>' in live:
                    print('Removed duplicate nested page folder:', path, '(page already at', dest.name + ')')
                    continue
            dest.write_text(text, encoding='utf-8')
            print('Flattened nested page folder:', dest)
        shutil.rmtree(temp, ignore_errors=True)


def heal_truncated_pages():
    """Fix pages whose closing </html> was cut off by the external publisher.

    seoul-color-correcting-makeup-shopping-guide.html (committed 2026-12-20) ends with
    `</body></html` and no `>`; that single missing character failed three daily runs.
    """
    files = [p for p in sorted(ROOT.glob('*.html')) if p.is_file()] + post_files()
    for path in files:
        html = path.read_text(encoding='utf-8', errors='ignore')
        if '</html>' in html:
            continue
        if re.search(r'</html\s*$', html):
            fixed = re.sub(r'</html\s*$', '</html>\n', html)
        elif html.rstrip().endswith('</body>'):
            fixed = html.rstrip() + '\n</html>\n'
        else:
            continue
        path.write_text(fixed, encoding='utf-8')
        print('Healed truncated closing tag:', path.relative_to(ROOT).as_posix())


def verify_feed():
    """rss.xml must stay a parseable feed with items; a lost XML root broke runs before."""
    import xml.etree.ElementTree as ET
    feed = ROOT / 'rss.xml'
    try:
        root = ET.parse(feed).getroot()
    except Exception as exc:
        import rebuild_rss
        rebuild_rss.main()
        root = ET.parse(feed).getroot()
        print('rss.xml rebuilt after a parse error:', exc)
    if root.tag != 'rss' or root.find('channel') is None:
        import rebuild_rss
        rebuild_rss.main()
        root = ET.parse(feed).getroot()
    if root.find('channel/item') is None:
        raise ValueError('rss.xml has no items after a rebuild')


def main():
    flatten_nested()
    heal_truncated_pages()
    day = datetime.now(timezone.utc).date()
    topic, tip = TOPICS[day.toordinal() % len(TOPICS)]
    heading = f'{topic}: a Seoul shopping checklist'
    posts = ROOT / 'posts'
    # The topic list rotates, so a heading can repeat months later. Give the repeat
    # a month marker instead of publishing a second page with the same <title>.
    already = any(f'<h1>{escape(heading)}</h1>' in f.read_text(encoding='utf-8')
                  for f in post_files())
    if already:
        heading = f'{heading} ({day.strftime("%B %Y")})'
    posts.mkdir(exist_ok=True)
    rel, body = render_post(day, heading, tip)
    target = ROOT / rel
    if target.is_dir():
        raise ValueError(f'refusing to write {rel}: a directory with that name exists')
    if not target.exists():
        target.write_text(patch(rel, body), encoding='utf-8')
        print('Published', rel)

    entries = []
    for path in sorted(post_files(), reverse=True):
        match = re.search(r'<h1>(.*?)</h1>', path.read_text(encoding='utf-8'))
        if match:
            entries.append((path.name, match.group(1)))
    guides = guide_entries()
    (ROOT / 'articles.html').write_text(render_archive(entries, guides), encoding='utf-8')

    index = ROOT / 'index.html'
    html = heal_homepage(index)
    start, end = '<!-- POSTS_START -->', '<!-- POSTS_END -->'
    latest = '<ul>' + ''.join(
        f'<li><a href="posts/{name}">{title_text}</a> · {name[:-5]}</li>' for name, title_text in entries[:5]
    ) + '</ul>'
    before, tail = html.split(start, 1)
    _, after = tail.split(end, 1)
    rebuilt = before + start + latest + end + after
    verify_document(rebuilt)
    index.write_text(rebuilt, encoding='utf-8')

    # Each block runs on its own: one failure (e.g. the stray *.html folder made
    # improve_seo read a directory) used to skip rebuild_sitemap behind it and the
    # check then reported every new guide as "sitemap.xml is missing ...".
    for module_name in ('improve_seo', 'add_related_links', 'add_structured_data', 'rebuild_sitemap'):
        try:
            importlib.import_module(module_name).main()
        except Exception as exc:
            print(f'{module_name} not refreshed:', exc)
    for module_name in ('add_engage', 'build_v3', 'rebuild_rss', 'submit_indexnow'):
        try:
            importlib.import_module(module_name).main()
        except Exception as exc:  # never fail the daily publish over the blocks
            print(f'{module_name} not refreshed:', exc)
    print('Archive, latest list and sitemap updated')
    try:
        import check_site
        if check_site.main() != 0:
            raise SystemExit('site check failed; fix the problems before the next publish')
    except ImportError:
        pass
    verify_feed()
    publish_from_ci()


def publish_from_ci():
    """Commit and push here when the run is in GitHub Actions, with a rebase retry.

    The hourly external publisher moves main during the run, so the workflow's own
    `git push` fails with 'fetch first' and the whole run turns red. Pushing from here
    (the step that follows then finds a clean index) survives that race, and it also
    commits rss.xml, which the workflow's git add list leaves out. Outside Actions this
    does nothing, so local runs never push.
    """
    import os
    import subprocess
    import time
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        return
    ident = ['-c', 'user.name=github-actions[bot]',
             '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com']

    def git(*args):
        return subprocess.run(['git', *ident, *args], cwd=ROOT, capture_output=True, text=True)

    git('add', '-A')
    if git('diff', '--cached', '--quiet').returncode == 0:
        print('Nothing to publish from this run.')
        return
    git('commit', '-m', 'Publish daily shopping checklist')
    last = ''
    for attempt in range(3):
        push = git('push', 'origin', 'HEAD:main')
        if push.returncode == 0:
            print('Pushed the daily checklist on attempt', attempt + 1)
            return
        last = push.stderr
        time.sleep(5 + attempt * 5)
        git('fetch', 'origin', 'main')
        rebase = git('rebase', 'origin/main')
        if rebase.returncode != 0:
            git('rebase', '--abort')
            last = rebase.stderr
            break
    raise SystemExit('could not push the daily checklist: ' + last.strip()[:400])


if __name__ == '__main__':
    main()
