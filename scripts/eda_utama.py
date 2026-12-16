#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) - DataCo Supply Chain Dataset
Tugas Besar BBK3BAB3 - Data Warehouse & Business Intelligence (2026)
Studi Kasus: Logistik & Supply Chain (Perspektif BSC: Proses Internal)
"""

import csv
import math
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = next(
    (p for p in [
        ROOT_DIR / "docs" / "DataCoSupplyChainDataset.csv",
        ROOT_DIR / "Dataset" / "DataCoSupplyChainDataset.csv",
        ROOT_DIR / "DataCoSupplyChainDataset.csv",
    ] if p.exists()),
    ROOT_DIR / "docs" / "DataCoSupplyChainDataset.csv",
)


def quantiles(sorted_vals):
    n = len(sorted_vals)
    def q(p):
        idx = p * (n - 1)
        lo = math.floor(idx)
        hi = math.ceil(idx)
        return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo)
    return q(0.25), q(0.50), q(0.75)


def main():
    with open(DATA_PATH, "r", encoding="latin-1", newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
        rows = list(reader)

    n_rows = len(rows)
    print(f"Dataset: {DATA_PATH.name}")
    print(f"Shape: {n_rows:,} rows x {len(cols)} columns")

    # 1. Exact duplicate rows & duplicate Order Item Id
    seen_item_ids = set()
    dup_item_ids = 0
    for r in rows:
        iid = r["Order Item Id"]
        if iid in seen_item_ids:
            dup_item_ids += 1
        seen_item_ids.add(iid)
    print(f"Duplicate Order Item Id: {dup_item_ids}")

    # 2. Missing values & constant columns
    print("\n=== MISSING VALUES & CONSTANT COLUMNS ===")
    for c in cols:
        nulls = sum(1 for r in rows if r[c] is None or r[c].strip() == "")
        if nulls > 0:
            print(f"  MISSING | {c}: {nulls:,} ({nulls / n_rows * 100:.4f}%)")
    for c in cols:
        uniq = {r[c] for r in rows if r[c] is not None and r[c].strip() != ""}
        if len(uniq) <= 1:
            print(f"  CONSTANT/EMPTY | {c}: unique={len(uniq)}, val={list(uniq)[:1]}")

    # 3. Dimension cardinality & structural integrity checks (for Star Schema)
    print("\n=== DIMENSION INTEGRITY & CARDINALITY CHECKS ===")
    # Customer attributes consistency per Customer Id
    cust_attrs = defaultdict(set)
    for r in rows:
        cust_attrs[r["Customer Id"]].add((
            r["Customer Fname"], r["Customer Lname"], r["Customer Segment"],
            r["Customer City"], r["Customer State"], r["Customer Country"], r["Customer Zipcode"]
        ))
    multi_cust = sum(1 for v in cust_attrs.values() if len(v) > 1)
    print(f"dim_customer: {len(cust_attrs):,} unique Customer Id | inconsistent attrs across rows: {multi_cust}")

    # Product attributes consistency per Product Card Id
    prod_attrs = defaultdict(set)
    prod_dept = defaultdict(set)
    for r in rows:
        prod_attrs[r["Product Card Id"]].add((
            r["Product Name"].strip(), r["Product Category Id"], r["Category Name"], r["Product Price"]
        ))
        prod_dept[r["Product Card Id"]].add((r["Department Id"], r["Department Name"]))
    multi_prod = sum(1 for v in prod_attrs.values() if len(v) > 1)
    multi_prod_dept = sum(1 for v in prod_dept.values() if len(v) > 1)
    print(f"dim_product: {len(prod_attrs):,} unique Product Card Id | inconsistent (name/cat/price): {multi_prod} | multi-dept products: {multi_prod_dept}")
    if multi_prod > 0:
        for pid, vals in prod_attrs.items():
            if len(vals) > 1:
                print(f"  Product Card Id {pid} variations: {vals}")

    # Category anomaly details
    cat_to_dept = defaultdict(set)
    cat_id_to_name = defaultdict(set)
    for r in rows:
        cat_id_to_name[r["Category Id"]].add(r["Category Name"])
        cat_to_dept[(r["Category Id"], r["Category Name"])].add((r["Department Id"], r["Department Name"]))
    print("Category Id 13 & 37 details:")
    for cid in ("13", "37"):
        print(f"  Category Id {cid}: name={cat_id_to_name[cid]}, dept={cat_to_dept[(cid, 'Electronics')]}")

    # Order location hierarchy uniqueness
    order_locs = set((r["Market"], r["Order Region"], r["Order Country"], r["Order State"], r["Order City"]) for r in rows)
    order_countries = set((r["Market"], r["Order Region"], r["Order Country"]) for r in rows)
    country_regions = defaultdict(set)
    for m, reg, ctry in order_countries:
        country_regions[ctry].add((m, reg))
    multi_reg_countries = {k: v for k, v in country_regions.items() if len(v) > 1}
    print(f"dim_location (Market/Region/Country/State/City): {len(order_locs):,} unique rows")
    print(f"Unique (Market, Region, Country): {len(order_countries)} | Countries in >1 region: {multi_reg_countries}")

    # Shipping mode & scheduled days mapping
    mode_sched = Counter((r["Shipping Mode"], r["Days for shipment (scheduled)"]) for r in rows)
    print("Shipping Mode -> Scheduled Days:", dict(sorted(mode_sched.items())))

    # Check negative/anomalous dates (shipping date < order date)
    neg_date_diff = 0
    date_diff_days = []
    date_mismatch_real = 0
    order_dates_only = set()
    ship_dates_only = set()
    for r in rows:
        od = datetime.strptime(r["order date (DateOrders)"], "%m/%d/%Y %H:%M")
        sd = datetime.strptime(r["shipping date (DateOrders)"], "%m/%d/%Y %H:%M")
        order_dates_only.add(od.date())
        ship_dates_only.add(sd.date())
        diff = (sd - od).total_seconds() / 86400.0
        date_diff_days.append(diff)
        if diff < 0:
            neg_date_diff += 1
        if abs(round(diff) - int(r["Days for shipping (real)"])) > 0:
            date_mismatch_real += 1
    print(f"Unique order dates: {len(order_dates_only)}, unique shipping dates: {len(ship_dates_only)}")
    print(f"shipping_date < order_date count: {neg_date_diff} | rounded(ship-order) != real_days: {date_mismatch_real}")

    # 4. Numerical distributions (item-level)
    print("\n=== NUMERICAL SUMMARY (ITEM LEVEL) ===")
    num_cols = [
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Order Item Quantity",
        "Order Item Product Price",
        "Order Item Discount",
        "Order Item Discount Rate",
        "Sales",
        "Order Item Total",
        "Order Profit Per Order",
        "Order Item Profit Ratio",
    ]
    for c in num_cols:
        vals = sorted(float(r[c]) for r in rows)
        q1, med, q3 = quantiles(vals)
        mean = statistics.fmean(vals)
        sd = statistics.stdev(vals)
        neg_cnt = sum(1 for v in vals if v < 0)
        print(
            f"  {c:30s} | min={vals[0]:9.2f} | Q1={q1:8.2f} | med={med:8.2f} | mean={mean:8.2f} | Q3={q3:8.2f} | max={vals[-1]:9.2f} | sd={sd:8.2f} | neg={neg_cnt:,}"
        )

    # 5. Order-level deep breakdowns for Internal Process KPIs
    by_order = {}
    items_per_order = Counter()
    for r in rows:
        oid = r["Order Id"]
        items_per_order[oid] += 1
        if oid not in by_order:
            by_order[oid] = r
    orders = list(by_order.values())
    print(f"\n=== ORDER-LEVEL PATTERNS (N={len(orders):,} orders) ===")
    print("Items per order distribution:", dict(sorted(Counter(items_per_order.values()).items())))

    # By Payment Type
    print("\nBy Payment Type (Order Level):")
    by_type = defaultdict(list)
    for r in orders:
        by_type[r["Type"]].append(r)
    for t, sub in sorted(by_type.items()):
        sh = [r for r in sub if r["Delivery Status"] != "Shipping canceled"]
        ot = sum(1 for r in sh if r["Delivery Status"] in ("Advance shipping", "Shipping on time"))
        canc = sum(1 for r in sub if r["Delivery Status"] == "Shipping canceled")
        fraud = sum(1 for r in sub if r["Order Status"] == "SUSPECTED_FRAUD")
        print(f"  {t:10s}: n={len(sub):6,d} | OTD={ot/len(sh)*100:5.2f}% | Canc={canc/len(sub)*100:5.2f}% | Fraud={fraud/len(sub)*100:5.2f}%")

    # By Customer Segment
    print("\nBy Customer Segment (Order Level):")
    by_seg = defaultdict(list)
    for r in orders:
        by_seg[r["Customer Segment"]].append(r)
    for s, sub in sorted(by_seg.items()):
        sh = [r for r in sub if r["Delivery Status"] != "Shipping canceled"]
        ot = sum(1 for r in sh if r["Delivery Status"] in ("Advance shipping", "Shipping on time"))
        canc = sum(1 for r in sub if r["Delivery Status"] == "Shipping canceled")
        print(f"  {s:12s}: n={len(sub):6,d} | OTD={ot/len(sh)*100:5.2f}% | Canc={canc/len(sub)*100:5.2f}%")

    # By Order Month (seasonality check)
    print("\nBy Order Month (Order Level):")
    by_mo = defaultdict(list)
    for r in orders:
        mo = int(r["order date (DateOrders)"].split("/")[0])
        by_mo[mo].append(r)
    for mo in range(1, 13):
        sub = by_mo[mo]
        sh = [r for r in sub if r["Delivery Status"] != "Shipping canceled"]
        ot = sum(1 for r in sh if r["Delivery Status"] in ("Advance shipping", "Shipping on time"))
        ar = statistics.fmean(int(r["Days for shipping (real)"]) for r in sh)
        print(f"  Month {mo:2d}: n={len(sub):5,d} | OTD={ot/len(sh)*100:5.2f}% | AvgReal={ar:.2f}d")

    # By Order Region (Top 10 by volume + worst/best OTD)
    print("\nBy Order Region (Order Level, sorted by OTD asc):")
    by_reg = defaultdict(list)
    for r in orders:
        by_reg[r["Order Region"]].append(r)
    reg_stats = []
    for reg, sub in by_reg.items():
        sh = [r for r in sub if r["Delivery Status"] != "Shipping canceled"]
        ot = sum(1 for r in sh if r["Delivery Status"] in ("Advance shipping", "Shipping on time"))
        ar = statistics.fmean(int(r["Days for shipping (real)"]) for r in sh)
        reg_stats.append((ot / len(sh) * 100, reg, len(sub), ar))
    for otd, reg, cnt, ar in sorted(reg_stats):
        print(f"  {reg:22s}: n={cnt:5,d} | OTD={otd:5.2f}% | AvgReal={ar:.2f}d")

    # By Shipping Mode x Real Days distribution (crucial insight!)
    print("\nShipping Mode x Real Days (Order Level, non-canceled):")
    mode_real = defaultdict(Counter)
    for r in orders:
        if r["Delivery Status"] != "Shipping canceled":
            mode_real[r["Shipping Mode"]][int(r["Days for shipping (real)"])] += 1
    for mode in ["Same Day", "First Class", "Second Class", "Standard Class"]:
        print(f"  {mode:15s}: {dict(sorted(mode_real[mode].items()))}")

    # Check Late_delivery_risk vs (real > sched) discrepancy (4423 items earlier!)
    print("\nDiscrepancy check: real > sched AND Late_delivery_risk == 0:")
    disc = Counter(
        (r["Delivery Status"], r["Order Status"])
        for r in rows
        if int(r["Days for shipping (real)"]) > int(r["Days for shipment (scheduled)"])
        and r["Late_delivery_risk"] == "0"
    )
    print(" ", dict(disc))


if __name__ == "__main__":
    main()
