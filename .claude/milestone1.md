# Milestone 1: task list

Living document. Edit freely: tick boxes, add, remove or reorder tasks. Every decision is the data engineer's; a decision is filled in only after it is made.

**Goal of Milestone 1** (course clarification):
1. Prepare the data: cleaning, integration, enrichment and wrangling.
2. Understand the features: which matter for the target, validated with correlation analysis and statistical tests. Readiness is shown through a data story.

**Target:** a review is negative with 1–2 stars and positive with 3–5 stars (decided in `notebooks/data_cleaning/order_reviews.ipynb`).

**Out of scope for now:** choosing or building a model. The model can change once the data, the plots and the correlations are understood.

---

## Phase 0: Cleaning (done)
- [x] Clean all nine raw tables, one notebook each, saved to `data/cleaned/`.
- [x] Report every change: `reports/data_cleaning.html`.

## Phase 1: Integration, building the joined tables
- [x] 1.1 A build script that reads `data/cleaned/` and writes the joined tables (structure: decision D1). Done 2026-12-09: `scripts/build_tables.py` → `data/processed/order_table.csv` (99,432 × 42), `data/processed/item_table.csv` (112,637 × 25).
- [x] 1.2 Self-checks in the script: one row per order, totals equal to the cleaned tables, no orders lost, the negative rate unchanged. Stop if a check fails. Done: 20 checks, all pass.
- [ ] 1.3 List what is missing after the join: orders without a review (768), without items (775), without a location. Treatment: decision D2.
- [x] 1.4 Update `reports/join_options.html`. Done 2026-12-09: status note, "What was built" (from `data/cleaned`) and the decisions with their outcome; the options analysis of 4 December (raw data) is kept as the evidence.

## Phase 2: Enrichment, calculating the features
- [ ] 2.1 Calculate the candidate features from the business case feature list, for example days late, delivery days, promised days, customer–seller distance, number of items, sellers and products, freight ratio, seller handover time, payment type and installments, category in English, weight and volume, and the seller's earlier bad-review rate. The final list: decision D3.
- [ ] 2.2 Add the target column `is_negative`.
- [ ] 2.3 Record for every feature when it is known: at purchase, at handover or at delivery.

## Phase 3: EDA on the joined data
- [ ] 3.1 Each feature on its own: distribution, missing values, extreme values.
- [ ] 3.2 Each feature against the target: the negative rate per band of values or per category.
- [ ] 3.3 Mixed-up effects: compare within groups, for example multi-seller orders within on-time orders and within late orders.
  Done 2026-12-09 for lateness: `notebooks/simpson_paradox.ipynb` → `reports/simpson_paradox.html`. No paradox; all three = D (not explained by lateness): multi orders are late less often (2+ sellers 1.0% vs 6.8%), and the on-time gaps are slightly larger than overall. Open: (a) the reading rule (report section 5) is a proposal awaiting a yes; (b) the one-delivery-date-per-order limit for multi-seller orders is untested; (c) other hidden factors (category, distance) not checked.
  Set-up decided 2026-12-09 (the Simpson's paradox check):
  - Late = delivered on a calendar date after the estimated delivery date (delivered on the promised day at any hour = on time).
  - Orders: delivered, with a review, without `dates_unreliable`.
  - Three comparisons, each split into on-time and late: multi-seller vs single-seller, multi-item vs single-item, multi-product vs single-product.
  - Method kept simple: the negative rate in each of the 4 groups, the gap overall and inside each group, each gap with a 95% margin of error. No pooled tests.
  - Outcome per comparison: A winner and loser swap places (paradox) · B gap gone · C gap smaller · D gap unchanged.
  - Files: `notebooks/simpson_paradox.ipynb`, `reports/simpson_paradox.html`.
  - Environment 2026-12-09: Python 3.14.10 installed on the Windows machine, `.venv` created from `requirements.txt`; `scipy` added to `requirements.txt`; `nbconvert` installed in `.venv` only (to run notebooks), not in `requirements.txt`.
- [ ] 3.4 Over time: orders and the negative rate per month.
- [ ] 3.5 Note anything missing from the data that the story or the features would need.

## Phase 4: Feature validation, correlation and statistical tests
- [ ] 4.1 Each feature against the target, with the test that fits its type (methods: decision D4):

  | Feature type | Correlation with the target | Test | Effect size |
  |---|---|---|---|
  | Number (days late, distance) | Point-biserial, Spearman | Mann-Whitney U | Rank-biserial |
  | Category (payment type, state) | – | Chi-square | Cramér's V |
  | Yes/no (late, multi-seller) | Phi | Chi-square | Difference in negative rate, with a confidence interval |

- [ ] 4.2 Features against each other: a Spearman correlation heatmap, to find features that measure the same thing.
- [ ] 4.3 Report effect sizes, not only p-values (with about 96,000 orders almost everything is "significant"). Correct for multiple tests.
- [ ] 4.4 Optional: mutual information, to catch relationships that are not a straight line.
- [ ] 4.5 A feature table that ranks the features by evidence, in `reports/`.
- [ ] 4.6 D3 sensitivity check, pre-registered 2026-12-09 before any product feature was compared with the target: repeat every product-feature analysis on single-product orders only (96.7%) and report whether the conclusions change.

## Phase 5: The data story
- [ ] 5.1 Pick a storyline (decision D5).
- [ ] 5.2 Five to seven charts that carry the story, ending with which features matter.
- [ ] 5.3 State the limits: 57% of negative reviews come from orders delivered on time, probably because of the product, which the features cannot see.

---

## Decisions (open until the data engineer decides)

| # | Question | Options | Decision |
|---|---|---|---|
| D1 | Which joined tables? | Order table only · order table and item table · other | **Order table and item table**, decided 2026-12-09: one row per order (99,432) as the main table, one row per item sold (112,637) for product, seller and category questions |
| D2 | Undelivered orders (2,957) and orders without items or a review | Include · leave out · report separately | **Include, with flags**, decided 2026-12-09: every order stays in the table with flags (delivered, has items, has review); features that cannot be computed stay empty, including distance for orders without a location (279 customer side, 220 seller side); each analysis filters explicitly |
| D3 | Orders with several products: whose product details count? | Most expensive item · summed · other | **Most expensive item**, decided 2026-12-09, before any product feature was compared with the target. Reason: simple to explain; it affects only the 3,235 orders (3.3%) with several different products, and the category only 785 (0.8%). Known risk: it assumes the review is about the main item, and the rest of the order is ignored. Details: "most expensive" = highest line total (price × units); a tie goes to the lowest `order_item_id`; weight and size per unit of the chosen product. Sensitivity check pre-registered as task 4.6 |
| D4 | Test methods and multiple-test correction | As in the table in 4.1 · other | open |
| D5 | Storyline | The journey of one order · a year at Olist · one seller's point of view · other | open |
| D6 | File format of the joined tables | CSV · Parquet (needs pyarrow) | **CSV**, decided 2026-12-09: no new package, same as `data/cleaned/`; readers pass `dtype` and `parse_dates` |
| D7 | Install `scipy` (statistical tests) and `scikit-learn` (mutual information) in `.venv` | Yes · no | **Yes**, installed 2026-12-07: scipy 1.18.1, scikit-learn 1.9.1 |
| D8 | When is the prediction made? Decides which features may be used. Can wait until modelling | Before delivery · after delivery | open |

## Deliverables (where things go)
- Build script: `scripts/build_tables.py`, writing to `data/processed/` (confirmed 2026-12-09).
- Notebooks: EDA, feature validation and story under `notebooks/`.
- Reports: the feature analysis as one HTML page in `reports/`.
