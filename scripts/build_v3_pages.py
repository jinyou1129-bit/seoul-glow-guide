#!/usr/bin/env python3
"""Build the two V3 guide pages for Seoul Glow from the site's own page shell.

Run: python3 scripts/build_v3_pages.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / 'best-olive-young-serums-and-ampoules-guide.html'
BASE = 'https://jinyou1129-bit.github.io/seoul-glow-guide/'

HEAD = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>{title}</title><meta name="description" content="{desc}">'
        '<link rel="stylesheet" href="./style.css">'
        '<link rel="alternate" type="application/rss+xml" title="Seoul Glow Guide RSS" '
        f'href="{BASE}rss.xml">\n')


def shell():
    ref = REF.read_text(encoding='utf-8')
    style = re.search(r'<style>.*?</style>', ref, re.S).group(0)
    header = re.search(r'<header>.*?</header>', ref, re.S).group(0)
    footer = ref[ref.find('<footer>'):]
    footer = re.sub(r'<!-- seo:related -->.*?</nav>\s*', '', footer, flags=re.S)
    footer = re.sub(r'<!-- engage:start -->.*?<!-- engage:end -->', '', footer, flags=re.S)
    footer = re.sub(r'<!-- v3:checklist:start -->.*?<!-- v3:checklist:end -->', '', footer, flags=re.S)
    return style, header, footer


def page(title, desc, body):
    style, header, footer = shell()
    return (HEAD.format(title=title, desc=desc) + style + '\n</head><body>' + header +
            '<main class="guide">' + body + '</main>' + footer)


def aftercare_body():
    return (
        '<p class="eyebrow">THE SEOUL CLINIC AFTERCARE EDIT</p>'
        '<h1>After a Facial or Laser in Seoul: Recovery Skincare That Stays Boring</h1>'
        '<p>You walked out of a clinic in Cheongdam or Myeongdong with a sheet of Korean instructions '
        'and a face that feels tight. The next few days matter more than the products you bought '
        'before the appointment. This guide keeps it simple: what to do, what to pause, and when to '
        'call the clinic.</p>'
        '<div class="notice"><p><strong>Read this first.</strong> Aftercare instructions differ by '
        'treatment — a hydrating facial, a peeling laser and an injectable are not the same. Your '
        'clinic’s written instructions and your practitioner’s advice come first. This page is general '
        'travel information, not medical advice.</p></div>'
        '<section><h2>1. Your clinic’s aftercare sheet beats any blog</h2>'
        '<p>Before you leave, photograph the instruction sheet and check four things: what to avoid, '
        'for how long, which products to stop, and how to reach the clinic if something looks wrong. '
        'If the sheet is only in Korean, ask staff to send an English or translated copy by message — '
        'most clinics will.</p>'
        '<ul>'
        '<li><strong>What was done?</strong> Write down the treatment name in Korean; you will need it '
        'if you see a pharmacist or another clinic.</li>'
        '<li><strong>What is normal?</strong> Mild redness, warmth or tightness for a day or two is '
        'commonly described. Ask what would be unusual for your specific treatment.</li>'
        '<li><strong>Who do I contact?</strong> Save the clinic’s number and opening hours in your '
        'phone before you leave the building.</li>'
        '</ul></section>'
        '<section><h2>2. The first 24 hours</h2>'
        '<ul>'
        '<li><strong>Skip makeup</strong> unless the clinic says otherwise; it is usually the first '
        'thing they ask you to pause.</li>'
        '<li><strong>No sauna, jjimjilbang, hot yoga or long hot showers</strong> — heat and sweat are '
        'commonly restricted for a short period.</li>'
        '<li><strong>No swimming</strong> in pools or the sea while skin is still healing.</li>'
        '<li><strong>Skip alcohol</strong> for the evening if the clinic advises it.</li>'
        '<li><strong>Sleep on a clean pillowcase</strong> and keep the room cool rather than hot.</li>'
        '</ul>'
        '<p>If you are travelling the next day, tell the clinic before booking: a long flight, a '
        'hiking day or a spa visit may change what they recommend.</p></section>'
        '<section><h2>3. Days 2–7: keep the routine boring</h2>'
        '<p>The temptation is to “help” recovery with a new serum. Resist it. A short, plain routine is '
        'easier to judge and less likely to sting.</p>'
        '<div class="picks">'
        '<article class="pick"><div><p class="tag">Step 1</p><h3>Gentle, non-foaming cleanser</h3>'
        '<p>Lukewarm water, fingertips, no cloth or brush. Pat dry instead of rubbing.</p></div></article>'
        '<article class="pick"><div><p class="tag">Step 2</p><h3>Plain moisturizer</h3>'
        '<p>A simple ceramide or glycerin cream — the kind you already tolerate — applied while skin '
        'is still slightly damp.</p></div></article>'
        '<article class="pick"><div><p class="tag">Step 3</p><h3>Sunscreen, every morning</h3>'
        '<p>Broad-spectrum SPF 30 or higher, reapplied as the label directs. A hat helps more than an '
        'extra layer of product.</p></div></article>'
        '<article class="pick"><div><p class="tag">Not yet</p><h3>Actives and exfoliants</h3>'
        '<p>Retinoids, vitamin C, AHA/BHA pads, scrubs, clay masks and sheet masks with fragrance: '
        'pause until the clinic clears them.</p></div></article>'
        '</div></section>'
        '<section><h2>4. How long to pause what</h2>'
        '<div class="notice"><p>The periods below are typical ranges travellers are often given. Your '
        'treatment and your skin decide the real answer — confirm with your clinic.</p></div>'
        '<div class="table-wrap"><table><thead><tr><th>Item</th><th>Typical pause</th><th>Ask before resuming</th></tr></thead>'
        '<tbody>'
        '<tr><td>Makeup and base</td><td>Often 24 hours, longer for deeper treatments</td><td>Whether tinted sunscreen counts</td></tr>'
        '<tr><td>Sauna, jjimjilbang, hot springs</td><td>Often 3–7 days</td><td>Whether steam rooms are also out</td></tr>'
        '<tr><td>Swimming pools and sea</td><td>Often until skin is fully closed</td><td>Whether a shower is fine</td></tr>'
        '<tr><td>Exercise that makes you sweat</td><td>Often 24–72 hours</td><td>Whether light walking is fine</td></tr>'
        '<tr><td>Exfoliating acids, retinoids, scrubs</td><td>Often 1–2 weeks</td><td>The exact restart date</td></tr>'
        '<tr><td>Waxing, threading, massage on the face</td><td>Often 1–2 weeks</td><td>Whether a facial massage is included</td></tr>'
        '<tr><td>Alcohol</td><td>Often 24–48 hours</td><td>Any interaction with medication</td></tr>'
        '</tbody></table></div></section>'
        '<section><h2>5. What to buy (and what not to)</h2>'
        '<p>If you need a recovery kit, four things cover most of it. Olive Young and pharmacies both '
        'stock them; ask staff for a fragrance-free option and show the ingredient list to your clinic '
        'if you are unsure.</p>'
        '<ul>'
        '<li><strong>A gentle cleanser</strong> you have used before, or a fragrance-free one.</li>'
        '<li><strong>A plain moisturizer</strong> with ceramides or glycerin — no acids, no fragrance.</li>'
        '<li><strong>A sunscreen</strong> you already tolerate; a hydrating formula is easier on '
        'tight-feeling skin.</li>'
        '<li><strong>Lip balm and a soft towel</strong> — small things that make the week easier.</li>'
        '</ul>'
        '<p>Skip anything marketed as “post-procedure” without checking with your clinic, skip '
        'multi-step routines, and do not start a new active ingredient to “fix” peeling.</p></section>'
        '<section><h2>6. Sun, heat and the rest of your trip</h2>'
        '<ul>'
        '<li>Many treatments leave skin more sun-sensitive for a while. Plan indoor sights for the '
        'next day or two and carry a hat.</li>'
        '<li>Reapply sunscreen through the day; a window seat and a long walk both add up.</li>'
        '<li>Keep the receipt and the clinic’s name — if you need a follow-up, another clinic will ask '
        'what was done and when.</li>'
        '</ul></section>'
        '<section><h2>7. When to contact the clinic</h2>'
        '<p>Call the clinic (or see a doctor) rather than waiting if you notice increasing pain, '
        'redness that spreads, swelling that gets worse after the first day, blistering, fever, pus or '
        'an unusual discharge. If the clinic is closed and you are worried, a pharmacist can advise on '
        'the next step; for urgent symptoms use a hospital emergency department.</p></section>'
        '<section><h2>Frequently asked questions</h2>'
        '<details><summary>Can I wear makeup the next day?</summary><p>Often not for the first 24 hours, '
        'and longer after deeper treatments. Ask your clinic before booking dinner plans; tinted '
        'sunscreen may count as makeup.</p></details>'
        '<details><summary>Can I go to a jjimjilbang or sauna?</summary><p>Usually not for several days. '
        'Heat and sweat are commonly restricted while skin is healing — confirm the period with your '
        'clinic, especially before a spa hotel stay.</p></details>'
        '<details><summary>Should I buy the products the clinic sells?</summary><p>Not necessarily. If '
        'the clinic recommends a specific product, ask what it is for so you can find an equivalent. A '
        'plain moisturizer and sunscreen you already tolerate are often enough.</p></details>'
        '<details><summary>Can I fly home straight after a treatment?</summary><p>Ask the clinic before '
        'booking. Cabin air, long days and sun exposure can affect comfort, and some treatments need a '
        'follow-up appointment.</p></details>'
        '<details><summary>Is this medical advice?</summary><p>No. It is general travel information. '
        'Your clinic’s instructions and a clinician’s assessment apply to your case.</p></details></section>'
        '<section><h2>More Seoul Glow guides</h2>'
        '<p>Pair this with <a href="./best-olive-young-moisturizing-creams-guide.html">the barrier-cream '
        'edit</a>, <a href="./best-olive-young-korean-sunscreens-guide.html">the sunscreen edit</a> and '
        '<a href="./korean-skincare-flashcards.html">the Korean phrase cards for staff</a>.</p></section>'
    )


def deals_body():
    return (
        '<p class="eyebrow">THE OLIVE YOUNG VALUE EDIT</p>'
        '<h1>Olive Young Sets, Points &amp; Coupons: How the Deals Actually Work</h1>'
        '<p>Olive Young is not one price list. The same serum can sit at three different prices in one '
        'store — shelf price, a 1+1 promotion, and an app-only price — and tax refund is a separate '
        'scheme again. Here is how the pieces fit together, and how to check before you pay.</p>'
        '<div class="notice"><p>Promotions, point rules and participating stores change often. Treat '
        'everything here as a method for checking, not a promise of a discount.</p></div>'
        '<section><h2>Five ways the price gets lower</h2>'
        '<div class="table-wrap"><table><thead><tr><th>What</th><th>How it usually works</th>'
        '<th>How to check</th></tr></thead><tbody>'
        '<tr><td><strong>Set or multi-pack</strong></td><td>Two or three items bundled, or a larger '
        'bottle with a gift</td><td>Divide the price by the total ml or sheet count</td></tr>'
        '<tr><td><strong>Refill pack</strong></td><td>A pouch that refills your existing jar, usually '
        'cheaper than the full pack</td><td>Confirm it fits the product you own</td></tr>'
        '<tr><td><strong>1+1 / 2+1</strong></td><td>Buy one, get one — often on masks, pads, cleansers '
        'and seasonal lines</td><td>Check the end date and whether the free item is the same size</td></tr>'
        '<tr><td><strong>Coupon or app price</strong></td><td>A barcode coupon, app-only price or '
        'member rate at checkout</td><td>Ask staff which coupon applies to this item today</td></tr>'
        '<tr><td><strong>Tax refund</strong></td><td>A refund of VAT for eligible visitors, either at '
        'the counter or at the airport</td><td>Bring your passport; ask about the minimum purchase</td></tr>'
        '</tbody></table></div></section>'
        '<section><h2>The only comparison that matters: price per ml</h2>'
        '<p>A “value set” is only value if the maths works. Two examples:</p>'
        '<ul>'
        '<li>Serum A: ₩28,000 for 50 ml = <strong>₩560 per ml</strong>.</li>'
        '<li>Serum B: ₩18,000 for 30 ml = <strong>₩600 per ml</strong>.</li>'
        '</ul>'
        '<p>The bigger bottle is the better deal here — but only if you will finish it before it '
        'expires and only if the formula suits you. For a first try, a smaller size you actually use '
        'beats a large one you leave in the hotel.</p>'
        '<p>For masks, divide by the number of sheets. For pads, divide by the count and check whether '
        'the tub is refillable.</p></section>'
        '<section><h2>Points and membership</h2>'
        '<ul>'
        '<li>Sign-up is usually free at the counter or in the app; you may need a phone number or '
        'email.</li>'
        '<li>Points are typically a small percentage of the purchase and often have an expiry date — '
        'ask when they expire before relying on them.</li>'
        '<li>Some promotions are member-only, so joining before checkout can change the price of the '
        'item already in your hand.</li>'
        '<li>If you shop as a visitor, ask whether the membership works with your passport details and '
        'whether points survive after you leave Korea.</li>'
        '</ul></section>'
        '<section><h2>Coupons and app-only prices</h2>'
        '<ul>'
        '<li>Check the app while you are in the aisle: some prices only appear there.</li>'
        '<li>Show the barcode at the counter before the item is scanned, not after payment.</li>'
        '<li>Coupons often exclude new releases, sets and already-discounted lines — ask which one '
        'applies to your basket.</li>'
        '<li>Photograph the coupon terms if they are only in Korean; “제외” means excluded.</li>'
        '</ul></section>'
        '<section><h2>Tax refund vs promotion: can you stack them?</h2>'
        '<p>Sometimes, but not always. Ask at the counter before paying: “택스 리펀 되나요?” (is a tax '
        'refund available?) and “이거 할인하고 같이 되나요?” (does it work together with this '
        'discount?). Keep every receipt in one envelope, and follow the airport instructions on the '
        'receipt — some purchases need customs validation before departure.</p></section>'
        '<section><h2>A 10-minute haul plan</h2>'
        '<ol>'
        '<li>Write your routine steps and a total budget before you enter.</li>'
        '<li>Pick one product per step; note the Korean name.</li>'
        '<li>Compare shelf price, set price and app price for each item.</li>'
        '<li>Ask which coupon applies and whether a 1+1 is running on that line.</li>'
        '<li>Add up the basket; drop anything that pushes you past the budget.</li>'
        '<li>Ask about tax refund before payment and keep the receipts together.</li>'
        '</ol></section>'
        '<section><h2>Frequently asked questions</h2>'
        '<details><summary>Are Olive Young sets always cheaper?</summary><p>Not always. Compare the price '
        'per ml or per sheet against the single item; a set can include a size or shade you did not '
        'want.</p></details>'
        '<details><summary>Do I need the app to get the best price?</summary><p>Sometimes. Some prices '
        'and coupons are app-only, so it is worth checking the app in the aisle — but the shelf price '
        'is still the reference point.</p></details>'
        '<details><summary>Can I use a coupon and a tax refund together?</summary><p>Often yes, but '
        'rules vary by branch and campaign. Ask before paying and keep the receipts for the airport '
        'step.</p></details>'
        '<details><summary>Do membership points expire?</summary><p>Usually they have an expiry, and the '
        'period can change. Ask at the counter or check the app before you count on them.</p></details>'
        '</section>'
        '<section><h2>More Seoul Glow guides</h2>'
        '<p>Next: <a href="./olive-young-tax-refund-and-shopping-guide.html">the tax refund walkthrough</a>, '
        '<a href="./top-10-olive-young-skincare-must-buys.html">the top-10 shortlist</a> and '
        '<a href="./korean-skincare-flashcards.html">the Korean phrase cards</a>.</p></section>'
    )


PAGES = {
    'skincare-after-facial-treatment-guide': (
        'After a Facial or Laser in Seoul: Recovery Skincare',
        'What to do and what to pause in the days after a facial, laser or peel in Seoul: clinic '
        'aftercare, a minimal routine, sun care and when to call the clinic.',
        aftercare_body),
    'olive-young-sets-points-and-coupons-guide': (
        'Olive Young Sets, Points & Coupons: How Deals Work',
        'How Olive Young sets, refills, membership points, coupons and tax-free shopping fit together, '
        'plus how to check the price per ml before you buy.',
        deals_body),
}


def main():
    for slug, (title, desc, body) in PAGES.items():
        (ROOT / f'{slug}.html').write_text(page(title, desc, body()), encoding='utf-8')
        print('wrote', slug)


if __name__ == '__main__':
    main()
