#!/usr/bin/env python3
"""Curated V3 data for Seoul Glow: quick takeaways, at-a-glance facts and a pre-trip checklist.

Prices are indicative shopping estimates written for travellers, never live quotes.
"""

PAGES = {
    'best-olive-young-cleansing-oils-and-balms-guide': {
        'takeaways': [
            'Six oils and balms plus a cleansing-water alternative — everything here is the first step of a double cleanse.',
            'Oil dissolves sunscreen and long-wear makeup; follow with a gentle water-based cleanser to rinse the residue.',
            'Oil cleansing loosens surface buildup but does not melt blackheads away or cure acne.',
        ],
        'best': 'Sunscreen, long-wear makeup, pore buildup',
        'slot': 'First cleanse, evening',
        'where': 'Banila Co, Manyo, Anua at Olive Young',
        'budget': '~₩15,000–30,000 (estimate)',
        'concern': 'oily',
        'items': [
            'Check the label for nut and essential oils',
            'Patch-test on the jawline first',
            'Confirm it emulsifies milky with water',
        ],
    },
    'best-olive-young-korean-sunscreens-guide': {
        'takeaways': [
            'Seven light, serum-like Korean SPFs — the dewy finish is cosmetic, not a measure of UV protection.',
            'Formulas sold in Korea can differ from export versions, so read the actual package label.',
            'Expect roughly ₩15,000–20,000 each; try a tester to judge cast on your skin tone.',
        ],
        'best': 'Daily UV protection without a heavy finish',
        'slot': 'Morning, last skincare step',
        'where': 'Round Lab, SKIN1004, Beauty of Joseon',
        'budget': '~₩15,000–20,000 (estimate)',
        'concern': 'dull',
        'items': [
            'Check SPF and PA on the package',
            'Ask for a tester for white cast',
            'Note the reapplication directions',
        ],
    },
    'best-olive-young-lip-tints-and-makeup-guide': {
        'takeaways': [
            'The Tanghulu look is glossy colour over a thin, even base — usually two or three products, not a full kit.',
            'Swatch in daylight: shade names and finishes vary between branches and seasons.',
            'Layer tint first, let it settle, then add a balm or gloss for shine.',
        ],
        'best': 'Glossy lip looks and a soft everyday base',
        'slot': 'Makeup, over sunscreen',
        'where': 'Rom&nd, Peripera, Amuse counters',
        'budget': '~₩11,000–25,000 per item (estimate)',
        'concern': 'dull',
        'items': [
            'Swatch hygienically on your hand',
            'Check the expiry once opened',
            'Ask staff for a mirror and remover',
        ],
    },
    'best-olive-young-moisturizing-creams-guide': {
        'takeaways': [
            'Seven textures from a light gel-cream to a rich ceramide cream — pick by texture, not by ranking.',
            'Very dry skin usually suits a ceramide cream; if you prefer light layers, start with a gel-cream.',
            'Cold air and indoor heating pull moisture out, so seal your serum with a cream at night.',
        ],
        'best': 'Dry, tight-feeling or sensitive skin',
        'slot': 'Evening (and morning if skin feels tight)',
        'where': 'Aestura, Round Lab, Illiyoon, Dr.G',
        'budget': '~₩18,000–35,000 (estimate)',
        'concern': 'dry',
        'items': [
            'Compare the volume per tub, not just the price',
            'Patch-test the richest cream',
            'Ask whether a refill pack exists',
        ],
    },
    'best-olive-young-serums-and-ampoules-guide': {
        'takeaways': [
            'Seven serums covering hydration, redness, texture and brightening.',
            'One serum is enough: apply after toner and before moisturizer.',
            'Do not start an exfoliating acid, a retinoid and vitamin C on the same night.',
        ],
        'best': 'Targeted concerns: dehydration, redness, rough texture',
        'slot': 'After toner, before moisturizer',
        'where': 'Torriden, Anua, Numbuzin, COSRX',
        'budget': '~₩15,000–30,000 (estimate)',
        'concern': 'dry',
        'items': [
            'Read the full ingredient list',
            'Skip snail mucin if you avoid animal ingredients',
            'Add one new serum at a time',
        ],
    },
    'best-olive-young-sheet-masks-guide': {
        'takeaways': [
            'Seven masks sorted by concern — the easiest souvenir to pack and the cheapest way to try a brand.',
            'A sheet mask gives temporary hydration; it is not a treatment for acne or pigmentation.',
            'Tea tree and fragrance can irritate sensitive skin, so patch-test first.',
        ],
        'best': 'A quick hydration boost after travel',
        'slot': 'Evening, one to three times a week',
        'where': 'Mediheal, Torriden, Abib, Round Lab',
        'budget': '~₩1,500–4,000 per mask (estimate)',
        'concern': 'sensitive',
        'items': [
            'Check the expiry date on the sachet',
            'Ask about multi-pack boxes',
            'Patch-test tea-tree masks',
        ],
    },
    'best-olive-young-toner-pads-guide': {
        'takeaways': [
            'Pre-soaked pads give you toner and a swipe-on step in one; some hydrate, others gently exfoliate.',
            'Not every pad exfoliates — check for AHA, BHA or PHA on the label before daily use.',
            'Avoid the eye area and do not scrub; place the pad and let it sit.',
        ],
        'best': 'Quick hydration or gentle texture care',
        'slot': 'After cleansing, before serum',
        'where': 'Mediheal, Anua, Abib, Skinfood',
        'budget': '~₩16,000–22,000 per tub (estimate)',
        'concern': 'oily',
        'items': [
            'Check whether the pad exfoliates',
            'Confirm how many pads are in the tub',
            'Ask about refill packs',
        ],
    },
    'kpop-idol-skincare-and-makeup-guide': {
        'takeaways': [
            'This is a look guide, not a routine guide: glossy lips, glass-skin prep and a camera-ready base.',
            'Retailer and artist claims are not proof of an idol’s daily routine, and the page labels what is unverified.',
            'Build the look with two or three products instead of buying a whole kit.',
        ],
        'best': 'Recreating idol-inspired lips and base',
        'slot': 'Shopping list plus makeup steps',
        'where': 'Olive Young Myeongdong, Hongdae, Gangnam',
        'budget': '~₩11,000–40,000 per look (estimate)',
        'concern': 'dull',
        'items': [
            'Compare swatches in daylight',
            'Save the Korean shade name',
            'Check whether the item is sold as a set',
        ],
    },
    'top-10-olive-young-skincare-must-buys': {
        'takeaways': [
            'Ten products with indicative won prices and the Korean names to show staff.',
            'This is an editorial shortlist, not a live bestseller ranking, and prices are estimates.',
            'Copy the Korean product names before you shop so staff can find stock quickly.',
        ],
        'best': 'A first, balanced Olive Young haul',
        'slot': 'All steps — one or two products per step',
        'where': 'Any Olive Young branch',
        'budget': '~₩10,000–30,000 per item (estimate)',
        'concern': 'dry',
        'items': [
            'Save the Korean product names',
            'Set a total budget before you enter',
            'Ask staff to check stock at this branch',
        ],
    },
    'olive-young-tax-refund-and-shopping-guide': {
        'takeaways': [
            'Bring your passport and ask whether the branch offers tax-free shopping and whether you qualify.',
            'Ask whether the refund is immediate at the counter or claimed later — the paperwork differs.',
            'Minimum purchase amounts, participating stores and rules change, so confirm in store and with customs.',
        ],
        'best': 'First-time tax-free shoppers',
        'slot': 'At checkout and again at the airport',
        'where': 'Olive Young flagship branches',
        'budget': 'Depends on the minimum purchase',
        'concern': 'dull',
        'items': [
            'Carry your passport all day',
            'Keep every receipt together',
            'Allow airport time for validation',
        ],
    },
    'korean-skincare-flashcards': {
        'takeaways': [
            'Eight Korean phrases to show staff: skin type, fragrance-free, ingredient checks and tax refund.',
            'Screenshot the cards or keep the page open so they work without data.',
            'The phrases describe preferences; symptoms that need a diagnosis belong with a clinician.',
        ],
        'best': 'Shopping without speaking Korean',
        'slot': 'In store, at the counter',
        'where': 'Any Olive Young or drugstore',
        'budget': 'Free',
        'concern': 'sensitive',
        'items': [
            'Screenshot the phrase cards',
            'Learn “얼마예요?” (how much is it?)',
            'Note your skin type in Korean',
        ],
    },
    # ---- new in V3 ----
    'skincare-after-facial-treatment-guide': {
        'takeaways': [
            'After a facial, laser or peel in Seoul, your clinic’s aftercare sheet outranks anything you read online.',
            'Keep the routine boring for a few days: gentle cleanser, plain moisturizer, sunscreen, no new actives.',
            'Ask the clinic what to avoid and for how long — makeup, sauna, swimming, alcohol and exfoliation all differ by treatment.',
        ],
        'best': 'The first three to seven days after an in-clinic treatment',
        'slot': 'Simplified routine until the clinic clears you',
        'where': 'Olive Young, pharmacies, your clinic’s own products',
        'budget': '₩20,000–60,000 for a basic recovery kit',
        'concern': 'sensitive',
        'items': [
            'Photograph the clinic’s aftercare instructions',
            'Ask which products to stop and for how long',
            'Note the clinic’s contact number for questions',
        ],
    },
    'olive-young-sets-points-and-coupons-guide': {
        'takeaways': [
            'Sets, refills and multi-packs usually beat buying singles, but compare the volume per won before assuming.',
            'Membership points, coupons and app-only prices stack differently by branch and campaign — ask at the counter.',
            'Tax-free shopping and store promotions are separate schemes; check both before you pay.',
        ],
        'best': 'Getting more per won on a bigger haul',
        'slot': 'Before checkout',
        'where': 'Olive Young stores and the Olive Young app',
        'budget': 'Saves roughly 10–30% on a planned haul (varies)',
        'concern': 'dull',
        'items': [
            'Compare price per ml or per sheet',
            'Ask which coupons apply today',
            'Ask whether tax refund stacks with the promotion',
        ],
    },
}
