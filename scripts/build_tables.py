"""Build the joined tables of Milestone 1, Phase 1, from data/cleaned/.

DRAFT, 2026-12-09. Decisions it follows (.claude/milestone1.md):
  D1  two tables: one row per order (main table) and one row per item sold.
  D2  every order is kept; flags say what it has; nothing is filtered here.
  D6  CSV.
  D3  the order carries the details of ONE product: the one with the highest
      line total (price x units) in the order; a tie goes to the product with
      the lowest order_item_id. Its weight and size are per unit.
      Fixed on 2026-12-09, before any product feature was compared with the target.
      In the order table, product_id and the product_* columns mean this product.

Apart from D3, only summaries with one possible answer are made per order:
counts and sums. The seller's location (orders with several sellers) and the
payment type (mixed payments) need a rule, so they are left out for now.

Reads:  data/cleaned/*.csv            (never changed)
Writes: <out>/order_table.csv, <out>/item_table.csv   (default out: data/processed)
Stops:  with an AssertionError when a self-check fails; nothing is written then.

Usage:  python scripts/build_tables.py [out_dir]
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEANED = ROOT / 'data' / 'cleaned'
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'data' / 'processed'

ORDER_DATES = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date',
               'order_delivered_customer_date', 'order_estimated_delivery_date']
REVIEW_DATES = ['review_creation_date', 'review_answer_timestamp']


# ---------------------------------------------------------------- load
def load():
    read = lambda name, **kw: pd.read_csv(CLEANED / f'{name}.csv', **kw)
    return {
        'orders': read('orders', parse_dates=ORDER_DATES),
        'customers': read('customers', dtype={'customer_zip_code_prefix': str}),
        'items': read('order_items', parse_dates=['shipping_limit_date']),
        'payments': read('order_payments'),
        'reviews': read('order_reviews', parse_dates=REVIEW_DATES),
        'products': read('products'),
        'translation': read('product_category_name_translation'),
        'sellers': read('sellers', dtype={'seller_zip_code_prefix': str}),
        'geo': read('geolocation_prefix', dtype={'geolocation_zip_code_prefix': str}),
    }


def location(geo, prefix_col, lat_col, lng_col):
    """The one location per zip prefix (median point), renamed for a join."""
    return geo[['geolocation_zip_code_prefix', 'geolocation_lat', 'geolocation_lng']].rename(columns={
        'geolocation_zip_code_prefix': prefix_col, 'geolocation_lat': lat_col, 'geolocation_lng': lng_col})


# ---------------------------------------------------------------- order table
def main_product(t):
    """D3: one product per order, with its details (per unit) and English category."""
    lines = t['items'].groupby(['order_id', 'product_id'], as_index=False).agg(
        line_total=('price', 'sum'), first_item=('order_item_id', 'min'))
    chosen = (lines.sort_values(['order_id', 'line_total', 'first_item'], ascending=[True, False, True])
                   .drop_duplicates('order_id')[['order_id', 'product_id']])
    details = t['products'].merge(t['translation'], on='product_category_name', how='left', validate='many_to_one')
    return chosen.merge(details, on='product_id', how='left', validate='many_to_one')


def build_order_table(t):
    o = t['orders']

    # customer: one per order (customer_id is unique per order)
    cust = t['customers'].merge(location(t['geo'], 'customer_zip_code_prefix', 'customer_lat', 'customer_lng'),
                                on='customer_zip_code_prefix', how='left')
    o = o.merge(cust, on='customer_id', how='left', validate='one_to_one')

    # items: counts and sums only (no rule needed)
    items = t['items'].groupby('order_id').agg(
        n_items=('order_item_id', 'size'),
        n_products=('product_id', 'nunique'),
        n_sellers=('seller_id', 'nunique'),
        total_price=('price', 'sum'),
        total_freight=('freight_value', 'sum'),
    ).reset_index()
    o = o.merge(items, on='order_id', how='left', validate='one_to_one')

    # D3: the product with the highest line total; tie -> lowest order_item_id
    o = o.merge(main_product(t), on='order_id', how='left', validate='one_to_one')

    # payments: counts and sums only
    pay = t['payments'].groupby('order_id').agg(
        n_payments=('payment_sequential', 'size'),
        total_paid=('payment_value', 'sum'),
        payment_mismatch=('payment_mismatch', 'any'),
    ).reset_index()
    o = o.merge(pay, on='order_id', how='left', validate='one_to_one')

    # review: already one per order after cleaning
    o = o.merge(t['reviews'], on='order_id', how='left', validate='one_to_one')

    # flags (D2): nothing is removed, every analysis filters explicitly
    o['is_delivered'] = o['order_status'].eq('delivered')
    o['has_items'] = o['n_items'].notna()
    o['has_payment'] = o['n_payments'].notna()
    o['has_review'] = o['review_score'].notna()
    o['has_customer_location'] = o['customer_lat'].notna()

    # counts are whole numbers; orders without items or payments keep them empty
    for c in ['n_items', 'n_products', 'n_sellers', 'n_payments']:
        o[c] = o[c].astype('Int64')
    o['review_score'] = o['review_score'].astype('Int64')
    # the 3 orders without a payment cannot be compared: False, as for orders without items (decided 2026-12-09)
    o['payment_mismatch'] = o['payment_mismatch'].fillna(False).astype(bool)
    return o


# ---------------------------------------------------------------- item table
def build_item_table(t):
    it = t['items']
    it = it.merge(t['products'], on='product_id', how='left', validate='many_to_one')
    it = it.merge(t['translation'], on='product_category_name', how='left', validate='many_to_one')
    sel = t['sellers'].merge(location(t['geo'], 'seller_zip_code_prefix', 'seller_lat', 'seller_lng'),
                             on='seller_zip_code_prefix', how='left')
    it = it.merge(sel, on='seller_id', how='left', validate='many_to_one')

    # the order's context, so product and seller questions can be asked against the review.
    # NOTE: the review repeats on every item of the order; count orders, not rows, for rates.
    ctx = t['orders'][['order_id', 'order_status', 'order_purchase_timestamp']].merge(
        t['reviews'][['order_id', 'review_score']], on='order_id', how='left', validate='one_to_one')
    it = it.merge(ctx, on='order_id', how='left', validate='many_to_one')
    it['review_score'] = it['review_score'].astype('Int64')
    it['has_seller_location'] = it['seller_lat'].notna()
    return it


# ---------------------------------------------------------------- self-checks (task 1.2)
def check(t, o, it):
    def ok(cond, msg):
        assert cond, f'CHECK FAILED: {msg}'
        print(f'  ok  {msg}')

    src_o, src_it, src_pay, src_rv = t['orders'], t['items'], t['payments'], t['reviews']
    neg = lambda s: (s.dropna() <= 2).mean()

    print('order table')
    ok(len(o) == len(src_o), f'one row per order: {len(o):,} rows = {len(src_o):,} orders')
    ok(o['order_id'].is_unique, 'order_id unique')
    ok(set(o['order_id']) == set(src_o['order_id']), 'no order lost or added')
    ok(round(o['total_price'].sum(), 2) == round(src_it['price'].sum(), 2),
       f'total price equals order_items: {src_it["price"].sum():,.2f}')
    ok(round(o['total_freight'].sum(), 2) == round(src_it['freight_value'].sum(), 2),
       f'total freight equals order_items: {src_it["freight_value"].sum():,.2f}')
    ok(round(o['total_paid'].sum(), 2) == round(src_pay['payment_value'].sum(), 2),
       f'total paid equals order_payments: {src_pay["payment_value"].sum():,.2f}')
    ok(o['n_items'].sum() == len(src_it), f'items counted: {len(src_it):,}')
    ok(o['has_review'].sum() == len(src_rv), f'reviews attached: {len(src_rv):,}')
    ok(abs(neg(o['review_score']) - neg(src_rv['review_score'])) < 1e-12,
       f'negative rate unchanged: {neg(src_rv["review_score"]):.4%}')
    ok(o['customer_unique_id'].notna().all(), 'every order has its customer')
    ok(o['product_id'].notna().eq(o['has_items']).all(), 'D3: every order with items has one chosen product, others none')
    ok(o.loc[o['has_items'], 'product_category_name_english'].notna().all(), 'D3: every chosen product has an English category')
    single = src_it.groupby('order_id')['product_id'].agg(['nunique', 'first'])
    single = single.loc[single['nunique'] == 1, 'first']
    ok((o.set_index('order_id').loc[single.index, 'product_id'] == single).all(),
       f'D3: single-product orders keep their only product ({len(single):,} orders)')
    multi = o['n_products'].gt(1).fillna(False)
    ok(all(pid in set(g) for pid, g in zip(o.loc[multi, 'product_id'],
           o.loc[multi, 'order_id'].map(src_it.groupby('order_id')['product_id'].unique()))),
       f'D3: in multi-product orders the chosen product is one of the order ({multi.sum():,} orders)')

    print('item table')
    ok(len(it) == len(src_it), f'one row per item: {len(it):,} rows')
    ok(not it.duplicated(['order_id', 'order_item_id']).any(), '(order_id, order_item_id) unique')
    ok(it['product_category_name'].notna().all(), 'every item has its product')
    ok(it['product_category_name_english'].notna().all(), 'every item has an English category')
    ok(it['seller_state'].notna().all(), 'every item has its seller')
    ok(round(it['price'].sum(), 2) == round(src_it['price'].sum(), 2), 'total price unchanged')

    print('flags (counted, not checked against a fixed number)')
    for f in ['is_delivered', 'has_items', 'has_payment', 'has_review', 'has_customer_location']:
        print(f'  {f:<24} False for {(~o[f]).sum():>5,} orders')
    print(f'  {"has_seller_location":<24} False for {(~it["has_seller_location"]).sum():>5,} items')


def write(df, path, dates):
    # one fixed date format: without it, pandas drops the time in a write batch where every
    # date is midnight, and a column with two formats is read back as text
    df.to_csv(path, index=False, date_format='%Y-%m-%d %H:%M:%S')
    back = pd.read_csv(path, parse_dates=dates, dtype={c: str for c in df.columns if 'zip_code_prefix' in c})
    assert back.shape == df.shape, f'read-back of {path.name}: shape {back.shape} != {df.shape}'
    for c in dates:
        assert pd.api.types.is_datetime64_any_dtype(back[c]), f'read-back of {path.name}: {c} is not a date'
        assert back[c].isna().sum() == df[c].isna().sum(), f'read-back of {path.name}: {c} lost values'
    print(f'  wrote {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}: {df.shape[0]:,} rows x {df.shape[1]} columns, read back ok')


def main():
    t = load()
    o = build_order_table(t)
    it = build_item_table(t)
    check(t, o, it)                     # stops here if anything is wrong
    OUT.mkdir(parents=True, exist_ok=True)
    print('writing')
    write(o, OUT / 'order_table.csv', ORDER_DATES + REVIEW_DATES)
    write(it, OUT / 'item_table.csv', ['shipping_limit_date', 'order_purchase_timestamp'])


if __name__ == '__main__':
    main()
