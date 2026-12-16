#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) - Data Pendukung World Bank LPI (2014-2018)
& Integrasi ke DataCo Supply Chain Dataset
"""

import csv
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
LPI_DIR = ROOT_DIR / "Dataset" / "API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084"
LPI_CSV = LPI_DIR / "API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv"
META_CSV = LPI_DIR / "Metadata_Country_API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv"
MAP_CSV = ROOT_DIR / "etl" / "country_mapping_es_to_en.csv"
DATACO_CSV = ROOT_DIR / "docs" / "DataCoSupplyChainDataset.csv"


def pick_lpi(scores, order_year):
    if not scores:
        return None, None
    pref = {
        2015: ["2014", "2016", "2018"],
        2016: ["2016", "2014", "2018"],
        2017: ["2016", "2018", "2014"],
        2018: ["2018", "2016", "2014"],
    }[order_year]
    for y in pref:
        if scores[y] is not None:
            return scores[y], int(y)
    return None, None


def main():
    lpi_by_iso = {}
    total_wb_rows = 0
    with open(LPI_CSV, "r", encoding="utf-8-sig", newline="") as f:
        for _ in range(4):
            next(f)
        for r in csv.DictReader(f):
            total_wb_rows += 1
            lpi_by_iso[r["Country Code"]] = {
                "name": r["Country Name"],
                "2014": float(r["2014"]) if r["2014"] else None,
                "2016": float(r["2016"]) if r["2016"] else None,
                "2018": float(r["2018"]) if r["2018"] else None,
            }

    meta_by_iso = {}
    with open(META_CSV, "r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            meta_by_iso[r["Country Code"]] = {
                "region": r.get("Region", "").strip(),
                "income": r.get("IncomeGroup", "").strip(),
            }

    with open(MAP_CSV, "r", encoding="utf-8", newline="") as f:
        cmap = {r["order_country_es"]: r for r in csv.DictReader(f)}

    print(f"World Bank LPI total rows (countries + aggregates): {total_wb_rows}")
    for y in ("2014", "2016", "2018"):
        vals = [v[y] for k, v in lpi_by_iso.items() if v[y] is not None and meta_by_iso.get(k, {}).get("region")]
        print(f"  Year {y} (countries only): n={len(vals)}, min={min(vals):.2f}, mean={statistics.fmean(vals):.2f}, max={max(vals):.2f}")

    # Coverage over 164 DataCo countries
    matched_countries = 0
    unmatched_countries = []
    for es, info in sorted(cmap.items()):
        iso = info["country_iso3"]
        sc = lpi_by_iso.get(iso)
        if sc and any(sc[y] is not None for y in ("2014", "2016", "2018")):
            matched_countries += 1
        else:
            unmatched_countries.append((es, info["order_country_en"], iso))

    print(f"\nCountry Join Coverage: {matched_countries}/164 ({matched_countries/164*100:.2f}%)")
    print("Unmatched countries/territories (10):", unmatched_countries)

    # Order-level integration
    orders = {}
    with open(DATACO_CSV, "r", encoding="latin-1", newline="") as f:
        for r in csv.DictReader(f):
            oid = r["Order Id"]
            if oid not in orders:
                orders[oid] = r

    tier_stats = defaultdict(lambda: {"total": 0, "shipped": 0, "on_time": 0, "real_sum": 0, "canc": 0})
    matched_orders = 0
    for r in orders.values():
        oy = int(r["order date (DateOrders)"].split("/")[2].split()[0])
        iso = cmap[r["Order Country"]]["country_iso3"]
        val, _ = pick_lpi(lpi_by_iso.get(iso), oy)
        if val is None:
            tier = "Unknown"
        else:
            matched_orders += 1
            if val >= 3.50:
                tier = "High (>= 3.50)"
            elif val >= 2.75:
                tier = "Medium (2.75-3.49)"
            else:
                tier = "Low (< 2.75)"
        st = tier_stats[tier]
        st["total"] += 1
        if r["Delivery Status"] == "Shipping canceled":
            st["canc"] += 1
        else:
            st["shipped"] += 1
            st["real_sum"] += int(r["Days for shipping (real)"])
            if r["Delivery Status"] in ("Advance shipping", "Shipping on time"):
                st["on_time"] += 1

    print(f"Order Join Coverage: {matched_orders:,}/{len(orders):,} ({matched_orders/len(orders)*100:.2f}%)")
    print("\nOrder Performance by LPI Tier:")
    for tier in ["High (>= 3.50)", "Medium (2.75-3.49)", "Low (< 2.75)", "Unknown"]:
        st = tier_stats[tier]
        otd = st["on_time"] / st["shipped"] * 100 if st["shipped"] else 0
        avg_d = st["real_sum"] / st["shipped"] if st["shipped"] else 0
        print(f"  {tier:20s} | orders={st['total']:6,d} | shipped={st['shipped']:6,d} | OTD={otd:5.2f}% | AvgReal={avg_d:.2f}d | Canc={st['canc']/st['total']*100:.2f}%")


if __name__ == "__main__":
    main()
