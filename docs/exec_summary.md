# Executive Summary — RetailRocket Product Analytics

**Audience:** growth / product / marketing leadership
**Window analyzed:** 2015-05-03 → 2015-09-18 (~4.5 months), 2.76M visitor events

## The question

For an e-commerce business with a large top-of-funnel but modest revenue, the
operative questions are: *Where in the journey are we losing people, which
visitors are worth pursuing, and where does the next dollar of effort pay off?*

## What the data says

### 1. The funnel leaks at discovery, not at checkout
Of 1.40M visitors who viewed a product, only **2.69%** added anything to cart.
But once an item is in the cart, **31%** convert to a purchase. The expensive
leak is **interest → intent** (view → cart), not **intent → purchase**.

**Implication:** product-page merchandising, pricing clarity, social proof, and
frictionless "add to cart" are higher-leverage than checkout optimization right
now.

### 2. Returning visitors are 6.6× more valuable
Multi-day (returning) visitors convert at **3.50%** vs **0.53%** for single-day
visitors — but they're only ~10% of traffic. The business is acquiring a huge
volume of one-and-done browsers and monetizing very few of them.

**Implication:** the highest-ROI growth program is almost certainly
**re-engagement** — email/SMS capture, retargeting, and reasons to come back —
rather than buying more top-of-funnel traffic.

### 3. Cart abandonment is large and addressable
**72%** of visitors who add to cart never purchase (27.1k of 37.7k). This is a
well-qualified audience showing explicit intent.

**Implication:** a cart-recovery program (reminders, limited incentives, stock
urgency) targets people who have already signaled they want the product.

### 4. Buyers decide fast
**78%** of buyers purchase within 24 hours of their first view, and **47%**
within the first hour. Consideration windows are short.

**Implication:** same-session nudges drive the most volume; recovery messaging
should fire within hours, not the typical multi-day drip.

### 5. Retention is structurally low
Week-1 cohort retention is ~3–5% and decays quickly — expected for largely
anonymous, single-session traffic, and a direct consequence of #2.

## Recommended priorities (in order)

1. **Re-engagement engine** — capture identity early; retarget single-day
   visitors. Biggest upside given the 6.6× conversion gap.
2. **View → cart optimization** — fix the dominant funnel leak via PDP
   merchandising, pricing/social proof, faster add-to-cart.
3. **Fast cart-recovery** — reminders within hours, focused on the 72% who
   abandon.
4. **Category-level merchandising** — reallocate attention toward categories
   that convert above average at comparable traffic.

## How to read this analysis

All figures and the underlying query results are reproducible from the SQL in
`sql/` and the scripts in `src/` (`make all`). Caveats — visitor-level funnel
definition, UTC timestamps, anonymized category ids, no channel/price/demographic
fields — are documented in the README.
