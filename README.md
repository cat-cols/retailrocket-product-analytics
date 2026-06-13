# RetailRocket Product Analytics

**Where does the e-commerce funnel leak, and what's the highest-ROI fix?**

A product-analytics deep dive into ~2.76M real visitor events (view → add-to-cart
→ purchase) from the public [RetailRocket](https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset)
e-commerce dataset, spanning **2015-05-03 → 2015-09-18** (~4.5 months).

The goal isn't to describe the data — it's to answer the questions a growth or
product team would actually ask: where are we losing customers, who converts,
and where should we spend the next dollar.

| Layer | Tooling |
|---|---|
| Warehouse | DuckDB (SQL) |
| Analysis | SQL + Python (pandas) |
| Visualization | matplotlib |
| Data | RetailRocket events, item categories, category tree |

---

## TL;DR — findings & recommendations

1. **The funnel leaks almost entirely at the *view → cart* step.** Only **2.69%**
   of visitors who view a product ever add one to cart; but **31%** of those who
   add to cart go on to buy. The intent-to-cart gap, not checkout, is the
   bottleneck. → *Invest in PDP merchandising, pricing/social proof, and faster
   "add to cart", not (yet) in checkout optimization.*

2. **Returning visitors convert 6.6× better** — **3.50%** vs **0.53%** for
   single-day visitors. But 90% of traffic is single-visit. → *A retargeting /
   email-capture program aimed at bringing visitors back is likely the single
   highest-leverage growth lever.*

3. **72% of carts are abandoned.** Of 37.7k visitors who carted, only 10.6k
   purchased. → *Cart-abandonment recovery (reminders, incentives) addresses a
   large, well-qualified audience.*

4. **Purchase decisions are fast.** **78% of buyers purchase within 24 hours** of
   their first view (47% within the first hour). → *Same-session nudges matter
   most; recovery messaging should fire within hours, not days.*

5. **Weekly retention is very low (~3–5% at week 1)**, consistent with mostly
   anonymous, single-session traffic. → *Reinforces #2: there is large untapped
   value in converting one-time browsers into repeat visitors.*

See the full write-up in [`docs/exec_summary.md`](docs/exec_summary.md).

---

## The funnel

![Funnel](outputs/figures/funnel.png)

| Stage | Visitors | % of visitors | Step conversion |
|---|---|---|---|
| Viewed | 1,404,179 | 100% | — |
| Added to cart | 37,722 | 2.69% | 2.69% |
| Purchased | 11,719 | 0.83% | 31.07% |

The drop from **view → cart** is where the funnel bleeds; the **cart → purchase**
step is comparatively healthy.

## Who converts: returning vs single-day visitors

![Segment conversion](outputs/figures/segment_conversion.png)

Repeat engagement is the strongest signal of purchase intent in the dataset —
a **6.6× lift** in conversion. Yet returning visitors are only ~10% of traffic,
so re-engagement is mostly upside.

## How long buyers take to decide

![Purchase latency](outputs/figures/purchase_latency.png)

Most purchases happen in the same session — recovery levers should be fast.

## Cohort retention

![Retention heatmap](outputs/figures/retention_heatmap.png)

Weekly acquisition cohorts and the share of each cohort still active in later
weeks. Retention falls off sharply, underscoring the single-session nature of
the traffic.

## Engagement trend & category conversion

![Weekly trend](outputs/figures/weekly_trend.png)

![Category conversion](outputs/figures/category_conversion.png)

Conversion varies meaningfully by category even at similar traffic levels —
useful for prioritizing merchandising and ad spend.

---

## Reproduce it

```bash
make setup      # create venv + install deps
make data       # download RetailRocket CSVs (Hugging Face mirror, no Kaggle auth)
make db         # build the DuckDB warehouse
make analysis   # run SQL, write outputs/tables + outputs/figures
# or simply: make all
```

Outputs are written to `outputs/tables/` (CSV) and `outputs/figures/` (PNG) and
are committed so the analysis is viewable without running anything.

## Repo structure

```
retailrocket-product-analytics/
├── sql/                 # one analytical query per file (funnel, cohorts, ...)
├── src/
│   ├── download_data.py # fetch raw CSVs from the public mirror
│   ├── build_db.py      # build the DuckDB warehouse
│   └── run_analysis.py  # run SQL -> tables + figures
├── outputs/
│   ├── tables/          # query results (CSV)
│   └── figures/         # charts (PNG)
├── docs/exec_summary.md # business write-up
└── data/raw/            # raw CSVs (gitignored)
```

## Method notes & caveats

- **Funnel is visitor-level** (distinct visitors reaching each stage), so
  percentages read as share of audience rather than raw event counts.
- **Categories** are derived from the latest `categoryid` per item in
  `item_properties`; items are anonymized integer ids, so categories are
  referenced by id.
- **Timestamps are UTC**; the store's local timezone is unknown, so intra-day
  timing is directional.
- Data is implicit-feedback behavioral data with no demographic, channel, or
  price fields, which bounds the segment dimensions available.
