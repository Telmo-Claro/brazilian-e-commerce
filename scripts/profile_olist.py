"""Read-only profiler for the Olist CSV set. Writes one HTML report + a JSON of findings."""
import sys, json, html, math
from pathlib import Path
import numpy as np
import pandas as pd

SRC = Path(sys.argv[1]); OUT = Path(sys.argv[2])

DATES = {
    "olist_orders_dataset.csv": ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
                                 "order_delivered_customer_date", "order_estimated_delivery_date"],
    "olist_order_items_dataset.csv": ["shipping_limit_date"],
    "olist_order_reviews_dataset.csv": ["review_creation_date", "review_answer_timestamp"],
}
ID_LIKE = lambda c: (c.endswith("_id") and c != "order_item_id") or "zip_code_prefix" in c  # keep as text

raw, typed, parsefail = {}, {}, {}
for f in sorted(SRC.glob("*.csv")):
    r = pd.read_csv(f, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    raw[f.name] = r
    t = r.replace("", np.nan)
    for c in t.columns:
        if c in DATES.get(f.name, []):
            p = pd.to_datetime(t[c], format="%Y-%m-%d %H:%M:%S", errors="coerce")
            bad = t[c].notna() & p.isna()
            parsefail[(f.name, c)] = (int(bad.sum()), t.loc[bad, c].head(5).tolist())
            t[c] = p
        elif not ID_LIKE(c):
            n = pd.to_numeric(t[c], errors="coerce")
            if t[c].notna().sum() and n.notna().sum() == t[c].notna().sum():
                t[c] = n
    typed[f.name] = t

def esc(x): return html.escape(str(x))
def fmt(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return "–"
    if isinstance(v, (int, np.integer)): return f"{v:,}"
    if isinstance(v, (float, np.floating)):
        return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:,.4g}"
    return esc(v)

def hist_svg(s, bins=30, log=False, w=320, h=90):
    s = s.dropna().astype(float)
    if s.empty: return ""
    lo, hi = s.min(), s.max()
    if lo == hi: hi = lo + 1
    cnt, edges = np.histogram(s, bins=bins, range=(lo, hi))
    m = cnt.max() or 1
    bw = w / bins; out = []
    for i, c in enumerate(cnt):
        bh = (math.log10(c + 1) / math.log10(m + 1) if log else c / m) * (h - 4)
        if c:
            out.append(f'<rect x="{i*bw+1:.1f}" y="{h-bh:.1f}" width="{max(bw-2,1):.1f}" height="{bh:.1f}" rx="1.5">'
                       f'<title>{edges[i]:,.4g} – {edges[i+1]:,.4g}: {c:,}</title></rect>')
    return (f'<svg class="hist" viewBox="0 0 {w} {h+14}" role="img" aria-label="histogram">{"".join(out)}'
            f'<line x1="0" x2="{w}" y1="{h}" y2="{h}" class="base"/>'
            f'<text x="0" y="{h+12}">{lo:,.4g}</text><text x="{w}" y="{h+12}" text-anchor="end">{hi:,.4g}</text></svg>')

def bars_html(vc, total, k=10):
    rows = []; m = vc.iloc[0] if len(vc) else 1
    for val, c in vc.head(k).items():
        rows.append(f'<div class="bar"><span class="bl" title="{esc(val)}">{esc(val) if val != "" else "<i>(empty)</i>"}</span>'
                    f'<span class="bt"><span class="bf" style="width:{100*c/m:.1f}%"></span></span>'
                    f'<span class="bv">{c:,} · {100*c/total:.1f}%</span></div>')
    return "".join(rows)

def month_svg(s, w=640, h=110):
    s = s.dropna()
    if s.empty: return ""
    vc = s.dt.to_period("M").value_counts().sort_index()
    idx = pd.period_range(vc.index.min(), vc.index.max(), freq="M"); vc = vc.reindex(idx, fill_value=0)
    n = len(vc); bw = w / n; m = vc.max() or 1; out = []
    for i, (p, c) in enumerate(vc.items()):
        bh = c / m * (h - 4)
        out.append(f'<rect x="{i*bw+1:.1f}" y="{h-bh:.1f}" width="{max(bw-2,1):.1f}" height="{bh:.1f}" rx="1.5"><title>{p}: {c:,}</title></rect>')
    return (f'<svg class="hist wide" viewBox="0 0 {w} {h+14}" role="img" aria-label="rows per month">{"".join(out)}'
            f'<line x1="0" x2="{w}" y1="{h}" y2="{h}" class="base"/><text x="0" y="{h+12}">{vc.index[0]}</text>'
            f'<text x="{w}" y="{h+12}" text-anchor="end">{vc.index[-1]}</text></svg>')

findings = []  # (tag, table, text)
def F(tag, table, text): findings.append((tag, table, text))

# ---------------- per-table profile ----------------
sections = []; overview = []
for name, t in typed.items():
    r = raw[name]; n = len(t)
    dup = int(r.duplicated().sum())
    overview.append((name, n, t.shape[1], dup, int((r == "").sum().sum())))
    if dup: F("high", name, f"{dup:,} exact duplicate rows ({100*dup/n:.1f}%).")
    rows = []; cards = []
    for c in t.columns:
        s = t[c]; nn = int(s.notna().sum()); miss = n - nn
        kind = "datetime" if pd.api.types.is_datetime64_any_dtype(s) else ("numeric" if pd.api.types.is_numeric_dtype(s) else "text")
        nu = int(s.nunique())
        extra = ""
        if kind == "text":
            ss = r[c]
            ws = int((ss != ss.str.strip()).sum())
            lens = ss[ss != ""].str.len()
            extra = f"len {lens.min() if len(lens) else '–'}–{lens.max() if len(lens) else '–'}" + (f"; {ws:,} with edge whitespace" if ws else "")
        rows.append(f"<tr><td><code>{esc(c)}</code></td><td>{kind}</td><td>{nn:,}</td>"
                    f"<td class='{'warn' if miss else ''}'>{miss:,} ({100*miss/n:.1f}%)</td><td>{nu:,}</td>"
                    f"<td>{'unique' if nu == nn and nn == n else ''}</td><td>{esc(extra)}</td></tr>")
        # cards
        if kind == "numeric":
            d = s.dropna(); q1, q3 = d.quantile([.25, .75]); iqr = q3 - q1
            out = int(((d < q1 - 1.5*iqr) | (d > q3 + 1.5*iqr)).sum())
            skew = float(d.skew()) if len(d) > 2 else 0
            stats = (f"<table class='mini'><tr><th>mean</th><th>std</th><th>min</th><th>p25</th><th>median</th><th>p75</th><th>max</th></tr>"
                     f"<tr><td>{fmt(d.mean())}</td><td>{fmt(d.std())}</td><td>{fmt(d.min())}</td><td>{fmt(q1)}</td><td>{fmt(d.median())}</td>"
                     f"<td>{fmt(q3)}</td><td>{fmt(d.max())}</td></tr></table>"
                     f"<p class='meta'>IQR outliers (1.5×): {out:,} ({100*out/max(len(d),1):.1f}%) · skew {skew:.2f} · zeros {int((d==0).sum()):,} · negatives {int((d<0).sum()):,}</p>")
            logscale = abs(skew) > 3
            cards.append(f"<div class='card'><h4><code>{esc(c)}</code></h4>{hist_svg(d, log=logscale)}"
                         f"<p class='meta'>{'log-scaled bar heights (heavy skew)' if logscale else 'linear bar heights'}</p>{stats}</div>")
        elif kind == "datetime":
            d = s.dropna(); pf = parsefail.get((name, c), (0, []))
            cards.append(f"<div class='card wide'><h4><code>{esc(c)}</code> · rows per month</h4>{month_svg(d)}"
                         f"<p class='meta'>range {d.min()} → {d.max()} · parse failures {pf[0]:,}"
                         f"{' e.g. ' + esc(pf[1]) if pf[0] else ''}</p></div>")
        elif kind == "text" and nu <= 5000 and not c.endswith("_id"):
            vc = r[c].value_counts()
            cards.append(f"<div class='card'><h4><code>{esc(c)}</code> · top {min(10,len(vc))} of {len(vc):,}</h4>{bars_html(vc, n)}</div>")
    # correlations
    num = t.select_dtypes("number")
    corr = ""
    if num.shape[1] >= 2:
        cm = num.corr(method="spearman")
        hdr = "".join(f"<th>{esc(c)}</th>" for c in cm.columns)
        body = ""
        for i, rc in enumerate(cm.index):
            cells = ""
            for j, cc in enumerate(cm.columns):
                v = cm.iloc[i, j]
                a = 0 if i == j or pd.isna(v) else min(abs(v), 1)
                col = "var(--pos)" if v >= 0 else "var(--neg)"
                cells += f"<td style='background:color-mix(in oklab, {col} {a*70:.0f}%, transparent)'>{'' if i==j else f'{v:.2f}'}</td>"
            body += f"<tr><th>{esc(rc)}</th>{cells}</tr>"
        corr = (f"<h3>Spearman correlation (numeric columns)</h3><div class='scroll'><table class='corr'><tr><th></th>{hdr}</tr>{body}</table></div>"
                f"<p class='meta'>Blue = positive, orange = negative; shade ∝ |ρ|. Pairwise-complete rows.</p>")
    sections.append(f"<section id='{esc(name)}'><h2>{esc(name)}</h2><p class='meta'>{n:,} rows × {t.shape[1]} columns · "
                    f"{dup:,} exact duplicate rows</p><div class='scroll'><table class='schema'><tr><th>column</th><th>inferred type</th>"
                    f"<th>non-null</th><th>missing</th><th>distinct</th><th>key?</th><th>notes</th></tr>{''.join(rows)}</table></div>"
                    f"<div class='cards'>{''.join(cards)}</div>{corr}</section>")

# ---------------- consistency checks ----------------
o = typed["olist_orders_dataset.csv"]; it = typed["olist_order_items_dataset.csv"]
pay = typed["olist_order_payments_dataset.csv"]; rv = typed["olist_order_reviews_dataset.csv"]
cu = typed["olist_customers_dataset.csv"]; pr = typed["olist_products_dataset.csv"]
se = typed["olist_sellers_dataset.csv"]; ge = typed["olist_geolocation_dataset.csv"]
tr = typed["product_category_name_translation.csv"]
checks = []  # (tag, check, result)
def C(tag, check, result): checks.append((tag, check, result))

for tbl, col, df in [("orders", "order_id", o), ("customers", "customer_id", cu), ("products", "product_id", pr),
                     ("sellers", "seller_id", se), ("reviews", "review_id", rv), ("translation", "product_category_name", tr)]:
    d = int(df[col].duplicated().sum())
    C("high", f"{tbl}.{col} unique", f"{d:,} duplicated values" + (" ✓" if d == 0 else ""))
d = int(it.duplicated(["order_id", "order_item_id"]).sum()); C("high", "order_items (order_id, order_item_id) unique", f"{d:,} duplicates")
d = int(pay.duplicated(["order_id", "payment_sequential"]).sum()); C("high", "payments (order_id, payment_sequential) unique", f"{d:,} duplicates")

def orphan(a, ac, b, bc, label):
    m = ~a[ac].dropna().isin(set(b[bc].dropna()))
    C("high", f"FK {label}", f"{int(m.sum()):,} of {a[ac].notna().sum():,} values not found ({100*m.mean():.2f}%)")
    return int(m.sum())
orphan(o, "customer_id", cu, "customer_id", "orders.customer_id → customers")
orphan(it, "order_id", o, "order_id", "order_items.order_id → orders")
orphan(it, "product_id", pr, "product_id", "order_items.product_id → products")
orphan(it, "seller_id", se, "seller_id", "order_items.seller_id → sellers")
orphan(pay, "order_id", o, "order_id", "payments.order_id → orders")
orphan(rv, "order_id", o, "order_id", "reviews.order_id → orders")
nc = orphan(pr, "product_category_name", tr, "product_category_name", "products.category → translation")
missing_cats = sorted(set(pr.product_category_name.dropna()) - set(tr.product_category_name))
C("high", "categories without English translation", esc(", ".join(missing_cats)) or "none")
orphan(cu, "customer_zip_code_prefix", ge, "geolocation_zip_code_prefix", "customers.zip → geolocation")
orphan(se, "seller_zip_code_prefix", ge, "geolocation_zip_code_prefix", "sellers.zip → geolocation")

# coverage
no_items = ~o.order_id.isin(set(it.order_id)); no_pay = ~o.order_id.isin(set(pay.order_id)); no_rev = ~o.order_id.isin(set(rv.order_id))
C("high", "orders with no items", f"{int(no_items.sum()):,}; their status: {esc(o.loc[no_items,'order_status'].value_counts().to_dict())}")
C("high", "orders with no payment", f"{int(no_pay.sum()):,}")
C("high", "orders with no review", f"{int(no_rev.sum()):,}")
rpo = rv.groupby("order_id").size(); C("high", "orders with >1 review", f"{int((rpo>1).sum()):,}")
rid = rv.groupby("review_id").order_id.nunique(); C("high", "review_ids attached to >1 order", f"{int((rid>1).sum()):,}")
C("high", "customer_id vs customer_unique_id", f"{cu.customer_id.nunique():,} customer_ids map to {cu.customer_unique_id.nunique():,} unique people; "
  f"{int((cu.groupby('customer_unique_id').size()>1).sum()):,} people have >1 customer_id")

# timestamps
seq = [("order_approved_at", "order_purchase_timestamp"), ("order_delivered_carrier_date", "order_approved_at"),
       ("order_delivered_customer_date", "order_delivered_carrier_date"), ("order_delivered_customer_date", "order_purchase_timestamp")]
for later, earlier in seq:
    both = o[later].notna() & o[earlier].notna()
    bad = int((o.loc[both, later] < o.loc[both, earlier]).sum())
    C("high", f"orders: {later} ≥ {earlier}", f"{bad:,} of {int(both.sum()):,} violate ({100*bad/max(both.sum(),1):.2f}%)")
late = o.order_delivered_customer_date.notna()
lt = int((o.loc[late, "order_delivered_customer_date"] > o.loc[late, "order_estimated_delivery_date"]).sum())
C("high", "delivered after estimated date", f"{lt:,} of {int(late.sum()):,} ({100*lt/late.sum():.1f}%)")
st = pd.crosstab(o.order_status, o.order_delivered_customer_date.notna().map({True: "has delivered date", False: "no delivered date"}))
C("high", "status vs delivered-date presence", st.to_html(classes="mini", border=0))
C("high", "delivered orders lacking delivered date", f"{int(((o.order_status=='delivered') & o.order_delivered_customer_date.isna()).sum()):,}")
C("high", "non-delivered orders with a delivered date", f"{int(((o.order_status!='delivered') & o.order_delivered_customer_date.notna()).sum()):,}")
b = rv.review_answer_timestamp < rv.review_creation_date; C("high", "reviews: answer ≥ creation", f"{int(b.sum()):,} violate")
mr = rv.merge(o[["order_id", "order_purchase_timestamp"]], on="order_id")
b = int((mr.review_creation_date < mr.order_purchase_timestamp.dt.normalize()).sum()); C("high", "review created before purchase date", f"{b:,}")

# items
g = it.groupby("order_id").order_item_id
seqok = (g.min() == 1) & (g.max() == g.size()) & (g.nunique() == g.size())
C("high", "order_item_id runs 1..n per order", f"{int((~seqok).sum()):,} orders break the sequence")
C("high", "item price ≤ 0", f"{int((it.price<=0).sum()):,}"); C("high", "freight_value = 0", f"{int((it.freight_value==0).sum()):,} (free shipping or missing?)")
ms = it.merge(o[["order_id", "order_purchase_timestamp"]], on="order_id")
b = int((ms.shipping_limit_date < ms.order_purchase_timestamp).sum()); C("high", "shipping_limit_date before purchase", f"{b:,}")

# payments
C("high", "payment_type values", esc(pay.payment_type.value_counts().to_dict()))
C("high", "payment_installments = 0", f"{int((pay.payment_installments==0).sum()):,}; types: {esc(pay.loc[pay.payment_installments==0,'payment_type'].value_counts().to_dict())}")
C("high", "payment_value = 0", f"{int((pay.payment_value==0).sum()):,}; types: {esc(pay.loc[pay.payment_value==0,'payment_type'].value_counts().to_dict())}")
C("high", "non-credit-card payments with installments > 1", f"{int(((pay.payment_type!='credit_card') & (pay.payment_installments>1)).sum()):,}")
ps = pay.groupby("order_id").payment_value.sum(); its = (it.price + it.freight_value).groupby(it.order_id).sum()
j = pd.concat([ps.rename("paid"), its.rename("items")], axis=1, join="inner"); diff = (j.paid - j["items"]).round(2)
C("high", "Σ payments vs Σ(price+freight) per order", f"{len(j):,} orders compared · |diff| ≤ 0.01: {int((diff.abs()<=0.01).sum()):,} · "
  f"paid more: {int((diff>0.01).sum()):,} · paid less: {int((diff<-0.01).sum()):,} · median |diff| where mismatched: {diff[diff.abs()>0.01].abs().median():.2f}")

# products
C("high", "products: column-name typos", "<code>product_name_lenght</code>, <code>product_description_lenght</code> (sic)")
dims = ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]
C("high", "products with zero weight", f"{int((pr.product_weight_g==0).sum()):,}")
C("high", "products missing category", f"{int(pr.product_category_name.isna().sum()):,}; of those, also missing name/desc/photos: "
  f"{int((pr.product_category_name.isna() & pr.product_name_lenght.isna()).sum()):,}")

# geolocation
inbr = ge.geolocation_lat.between(-34, 5.5) & ge.geolocation_lng.between(-74.5, -34)
C("high", "geolocation points outside Brazil bounding box (lat −34…5.5, lng −74.5…−34)", f"{int((~inbr).sum()):,}")
zp = ge.groupby("geolocation_zip_code_prefix").size()
C("high", "geolocation rows per zip prefix", f"{len(zp):,} prefixes; median {zp.median():.0f}, max {zp.max():,} rows → not one point per prefix")
zst = ge.groupby("geolocation_zip_code_prefix").geolocation_state.nunique()
C("high", "zip prefixes mapped to >1 state", f"{int((zst>1).sum()):,}")
cities = ge.geolocation_city.nunique(); norm = ge.geolocation_city.str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii").str.lower().str.strip().nunique()
C("med", "geolocation city spelling variants", f"{cities:,} raw city strings → {norm:,} after accent/case folding (accent/spelling inconsistency)")
z5 = {k: int((raw[k][c].str.len() != 5).sum()) for k, c in [("olist_customers_dataset.csv", "customer_zip_code_prefix"),
     ("olist_sellers_dataset.csv", "seller_zip_code_prefix"), ("olist_geolocation_dataset.csv", "geolocation_zip_code_prefix")]}
C("high", "zip prefixes not 5 chars (leading zeros kept as text?)", esc(z5))
C("high", "seller_city odd values", esc(se.seller_city[se.seller_city.str.contains(r"[\d/@\\]|sp$", regex=True)].unique()[:12].tolist()))

# reviews text
C("high", "review comment title / message present", f"title {int(rv.review_comment_title.notna().sum()):,} ({100*rv.review_comment_title.notna().mean():.1f}%) · "
  f"message {int(rv.review_comment_message.notna().sum()):,} ({100*rv.review_comment_message.notna().mean():.1f}%)")

# ---------------- render ----------------
ov = "".join(f"<tr><td><a href='#{esc(a)}'>{esc(a)}</a></td><td>{b:,}</td><td>{c}</td><td>{d:,}</td><td>{e:,}</td></tr>" for a, b, c, d, e in overview)
ck = "".join(f"<tr><td><span class='tag {t}'>{t}</span></td><td>{esc(c)}</td><td>{r}</td></tr>" for t, c, r in checks)
nav = "".join(f"<a href='#{esc(a)}'>{esc(a.replace('olist_','').replace('_dataset.csv','').replace('.csv',''))}</a>" for a, *_ in overview)

CSS = """
:root{--bg:#fff;--fg:#191919;--mut:#666;--line:#e3e3e3;--s1:#257de0;--pos:#257de0;--neg:#f47230;--warn:#b35c00;--card:#fafafa}
@media (prefers-color-scheme:dark){:root{--bg:#191919;--fg:#efefef;--mut:#9c9c9c;--line:#333;--s1:#338ced;--pos:#338ced;--neg:#e76624;--warn:#f2a600;--card:#202020;color-scheme:dark}}
body{background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,sans-serif;margin:0;padding:0 16px 64px}
main{max-width:1180px;margin:auto}h1{margin:24px 0 4px}h2{margin-top:48px;border-bottom:1px solid var(--line);padding-bottom:6px}
.meta{color:var(--mut);font-size:12px;margin:4px 0}nav{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;z-index:2}
a{color:var(--s1);text-decoration:none}table{border-collapse:collapse;font-size:13px}th,td{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
th{font-weight:600}.scroll{overflow-x:auto}td.warn{color:var(--warn);font-weight:600}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px;margin-top:16px}.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.card.wide{grid-column:1/-1}h4{margin:0 0 8px;font-size:13px}.hist{width:100%;height:auto;display:block}.hist rect{fill:var(--s1)}.hist rect:hover{opacity:.7}
.hist .base{stroke:var(--line)}.hist text{fill:var(--mut);font-size:10px}.mini td,.mini th{padding:2px 6px;font-size:12px}
.bar{display:grid;grid-template-columns:minmax(0,38%) 1fr auto;gap:8px;align-items:center;font-size:12px;margin:2px 0}.bl{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bt{background:var(--line);border-radius:3px;height:8px}.bf{display:block;height:8px;background:var(--s1);border-radius:3px}.bv{color:var(--mut);font-variant-numeric:tabular-nums}
.corr td{text-align:center;min-width:52px;font-variant-numeric:tabular-nums}.tag{font-size:11px;padding:1px 6px;border-radius:9px;border:1px solid var(--line)}
.tag.high{border-color:var(--s1)}.tag.med{border-color:var(--warn)}code{font-size:12px}.box{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px}
"""
doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Olist Profile</title><style>{CSS}</style></head><body><main>
<h1>Olist dataset profile</h1><p class="meta">Source: <code>{esc(SRC)}</code> · read-only, nothing cleaned, imputed or dropped ·
generated by profile skill. Every value below is computed from the files ([high]) unless tagged otherwise.</p>
<nav><a href="#overview">overview</a><a href="#checks">consistency checks</a>{nav}</nav>
<section id="overview"><h2>Overview</h2><div class="scroll"><table><tr><th>table</th><th>rows</th><th>cols</th><th>exact dup rows</th><th>empty cells</th></tr>{ov}</table></div>
<p class="meta">All files read as text first (zip prefixes and IDs kept as strings); numeric columns inferred only when every non-empty value parses; dates parsed with strict
<code>%Y-%m-%d %H:%M:%S</code>.</p></section>
<section id="checks"><h2>Keys, joins and internal consistency</h2><div class="scroll"><table><tr><th>evidence</th><th>check</th><th>result</th></tr>{ck}</table></div></section>
{''.join(sections)}</main></body></html>"""
OUT.write_text(doc, encoding="utf-8")
json.dump({"checks": [(t, c, r) for t, c, r in checks if "<table" not in r], "overview": overview, "findings": findings,
           "parsefail": {f"{k[0]}:{k[1]}": v for k, v in parsefail.items()}}, open(OUT.with_suffix(".json"), "w"), indent=1, default=str)
print("ok", OUT)
