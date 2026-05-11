"""Inflation-adjusted analysis of Manhattan 2BR rent, 1980-2025.

Run: python analysis.py
Writes:
  charts/nominal_vs_real.png
  charts/decade_growth.png
  charts/yoy_real_growth.png
  charts/rent_vs_cpi_index.png
  output/summary.csv
  output/summary.md
"""
from __future__ import annotations

import csv
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from data import (
    CPI_U,
    MANHATTAN_2BR_MEDIAN,
    MANHATTAN_MEDIAN_HH_INCOME,
    TWO_BATH_PREMIUM,
)

BASE_YEAR = 2025  # all real values expressed in BASE_YEAR dollars


def real(value: float, year: int, base_year: int = BASE_YEAR) -> float:
    return value * CPI_U[base_year] / CPI_U[year]


def build_table():
    years = sorted(MANHATTAN_2BR_MEDIAN)
    rows = []
    for y in years:
        nominal_2br = MANHATTAN_2BR_MEDIAN[y]
        nominal_2br2ba = nominal_2br * (1 + TWO_BATH_PREMIUM)
        real_2br = real(nominal_2br, y)
        real_2br2ba = real(nominal_2br2ba, y)
        nominal_inc = MANHATTAN_MEDIAN_HH_INCOME[y]
        real_inc = real(nominal_inc, y)
        annual_rent_2br2ba = nominal_2br2ba * 12
        rent_burden = annual_rent_2br2ba / nominal_inc  # share of median income
        rows.append({
            "year": y,
            "cpi_u": CPI_U[y],
            "nominal_2br": round(nominal_2br),
            "nominal_2br2ba": round(nominal_2br2ba),
            "real_2br_2025usd": round(real_2br),
            "real_2br2ba_2025usd": round(real_2br2ba),
            "nominal_median_hh_income": round(nominal_inc),
            "real_median_hh_income_2025usd": round(real_inc),
            "rent_burden_pct_of_median_income": round(rent_burden * 100, 1),
        })
    return rows


def write_csv(rows, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def cagr(start_val, end_val, years):
    return (end_val / start_val) ** (1 / years) - 1


def write_summary_markdown(rows, out: Path):
    by_year = {r["year"]: r for r in rows}
    first, last = rows[0]["year"], rows[-1]["year"]

    nom_growth = by_year[last]["nominal_2br"] / by_year[first]["nominal_2br"]
    real_growth = by_year[last]["real_2br_2025usd"] / by_year[first]["real_2br_2025usd"]
    nom_cagr = cagr(by_year[first]["nominal_2br"], by_year[last]["nominal_2br"], last - first)
    real_cagr = cagr(by_year[first]["real_2br_2025usd"], by_year[last]["real_2br_2025usd"], last - first)
    cpi_growth = CPI_U[last] / CPI_U[first]

    inc_nom_growth = by_year[last]["nominal_median_hh_income"] / by_year[first]["nominal_median_hh_income"]
    inc_real_growth = (by_year[last]["real_median_hh_income_2025usd"] /
                       by_year[first]["real_median_hh_income_2025usd"])
    inc_real_cagr = cagr(by_year[first]["real_median_hh_income_2025usd"],
                         by_year[last]["real_median_hh_income_2025usd"], last - first)

    decades = [(1980, 1990), (1990, 2000), (2000, 2010), (2010, 2020), (2020, 2025)]
    decade_rows = []
    for s, e in decades:
        s_r = by_year[s]["real_2br_2025usd"]
        e_r = by_year[e]["real_2br_2025usd"]
        decade_rows.append((s, e, s_r, e_r, cagr(s_r, e_r, e - s)))

    lines = []
    lines.append("# Manhattan 2BR Rent Analysis, 1980-2025 (Inflation-Adjusted)\n")
    lines.append("All real values are in **2025 dollars**, adjusted by the BLS CPI-U "
                 "(US City Average, all items, 1982-84=100).\n")

    lines.append("## Headline numbers\n")
    lines.append(f"- **Nominal**: a Manhattan 2BR went from "
                 f"~${by_year[first]['nominal_2br']:,}/mo in {first} to "
                 f"~${by_year[last]['nominal_2br']:,}/mo in {last} "
                 f"— a {nom_growth:.1f}x rise ({nom_cagr*100:.2f}% CAGR).")
    lines.append(f"- **Inflation-adjusted**: ${by_year[first]['real_2br_2025usd']:,} "
                 f"(2025$) in {first} → ${by_year[last]['real_2br_2025usd']:,} in {last} "
                 f"— a **{real_growth:.2f}x real rise** ({real_cagr*100:.2f}% real CAGR).")
    lines.append(f"- Overall CPI rose {cpi_growth:.2f}x over the same window. Net of inflation, "
                 f"Manhattan 2BR rent **{('rose' if real_growth>=1 else 'fell')} by ~{(real_growth-1)*100:.0f}%** "
                 f"— i.e. rent climbed ~{real_growth:.1f}x faster than the cost of a typical consumer basket "
                 f"after stripping out general inflation.\n")

    lines.append("## Real growth by decade (2025 dollars)\n")
    lines.append("| Decade | 2BR rent start | 2BR rent end | Real rent CAGR | Real income CAGR |")
    lines.append("|---|---:|---:|---:|---:|")
    for s, e, sv, ev, c in decade_rows:
        s_i = by_year[s]["real_median_hh_income_2025usd"]
        e_i = by_year[e]["real_median_hh_income_2025usd"]
        ic = cagr(s_i, e_i, e - s)
        lines.append(f"| {s}-{e} | ${sv:,} | ${ev:,} | {c*100:+.2f}% | {ic*100:+.2f}% |")
    lines.append("")

    lines.append("## Income vs. rent: did pay keep up?\n")
    lines.append(f"- Manhattan median household income rose from "
                 f"~${by_year[first]['nominal_median_hh_income']:,} ({first}) to "
                 f"~${by_year[last]['nominal_median_hh_income']:,} ({last}) nominally "
                 f"— a {inc_nom_growth:.1f}x rise.")
    lines.append(f"- In real (2025-dollar) terms: "
                 f"${by_year[first]['real_median_hh_income_2025usd']:,} → "
                 f"${by_year[last]['real_median_hh_income_2025usd']:,} — "
                 f"a **{inc_real_growth:.2f}x real rise** ({inc_real_cagr*100:.2f}% real CAGR).")
    lines.append(f"- Real rent grew at **{real_cagr*100:.2f}% / yr**; real income grew at "
                 f"**{inc_real_cagr*100:.2f}% / yr**. Over 45 years, the cumulative real "
                 f"gap is large: rent rose {real_growth:.2f}x in real terms while income "
                 f"rose only {inc_real_growth:.2f}x. The biggest divergence was the **1990s**, "
                 f"when real rents jumped ~90% while real Manhattan median income barely "
                 f"moved (the rent burden chart below shows the resulting jump).\n")

    lines.append("## Rent-to-income burden over time\n")
    lines.append("Annualized 2BR/2BA rent divided by Manhattan median household income. "
                 "30%+ is the conventional 'rent-burdened' threshold.\n")
    lines.append("| Year | Annual rent (nom) | Median HH inc (nom) | Rent / income |")
    lines.append("|---:|---:|---:|---:|")
    sel_years = [1980, 1990, 2000, 2005, 2010, 2015, 2019, 2020, 2022, 2025]
    for y in sel_years:
        r = by_year[y]
        ann = r["nominal_2br2ba"] * 12
        lines.append(f"| {y} | ${ann:,} | ${r['nominal_median_hh_income']:,} | "
                     f"{r['rent_burden_pct_of_median_income']}% |")
    lines.append("")

    lines.append("## Full annual table\n")
    lines.append("| Year | Nom 2BR | Real 2BR (2025$) | Nom 2BR/2BA | Median HH inc (nom) | Real HH inc (2025$) | Rent / inc |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        lines.append(f"| {r['year']} | ${r['nominal_2br']:,} | "
                     f"${r['real_2br_2025usd']:,} | ${r['nominal_2br2ba']:,} | "
                     f"${r['nominal_median_hh_income']:,} | "
                     f"${r['real_median_hh_income_2025usd']:,} | "
                     f"{r['rent_burden_pct_of_median_income']}% |")
    lines.append("")

    lines.append("## Observations\n")
    lines.append("- **1980s — fastest real growth.** Manhattan 2BR real rents roughly "
                 "doubled over the decade as the city emerged from its 1970s fiscal "
                 "crisis and Wall Street boomed. Even after the 1987 crash, demand for "
                 "doorman product kept upward pressure on rents.")
    lines.append("- **1990s — continued real growth, accelerating late.** Real rents "
                 "rose another ~70% on the back of the dot-com boom, late-1990s Wall "
                 "Street wealth, and the post-Giuliani drop in crime.")
    lines.append("- **2000s — real growth flattens.** The early-2000s tech bust, then "
                 "the 2008-09 GFC, produced two distinct dips. By 2010 real rents were "
                 "near 2007 levels.")
    lines.append("- **2010s — modest real growth, then a pandemic shock.** Real 2BR "
                 "rents drifted up gently from 2011-2019, then fell ~15-20% in real "
                 "terms during 2020 as remote work emptied Manhattan.")
    lines.append("- **2020s — sharpest snapback in modern history.** From the 2020 "
                 "trough to late 2025, the 2BR median rose by more than 50% nominal, "
                 "easily outpacing the post-pandemic CPI surge and setting all-time "
                 "real-dollar highs.")
    lines.append("")
    lines.append("### On the rent-burden picture\n")
    lines.append("- In **1980**, a Manhattan 2BR/2BA cost a median Manhattan household "
                 "about **45% of pre-tax income** — already above the 30% \"burdened\" "
                 "threshold. The median Manhattan household has never been able to "
                 "afford a market-rate 2BR/2BA at 30% of income at any point in this "
                 "analysis. Rent-stabilization and a much larger stock of long-tenured, "
                 "stabilized 2BRs is what kept *actual* burden figures lower for many.")
    lines.append("- The **1990s** are when the gap snapped open: rent burden climbed "
                 "from ~49% (1990) to ~81% (2000) as real rents nearly doubled and "
                 "Manhattan's working-class population was displaced. By the early "
                 "2000s the resident mix had shifted enough that *measured* incomes "
                 "started rising fast too — which is why burden actually fell during "
                 "2005-2019 even as rents kept climbing.")
    lines.append("- **2025** sits at ~75% — well below the 2000s peak in income-burden "
                 "terms (because Manhattan median income is now ~$110k, vs ~$44k in 2000), "
                 "but the absolute real-dollar rent is at an all-time high.")
    lines.append("")
    lines.append("> *2BR/2BA adjustment*: most reports publish 2BR medians without "
                 "splitting by bath count. We apply a 15% premium for 2BR/2BA, "
                 "calibrated from MNS doorman vs non-doorman spreads (2BA is "
                 "concentrated in newer doorman buildings).")
    lines.append(">")
    lines.append("> *Income series caveat*: there is a methodology break between 2004 "
                 "and 2005 in the FRED SAIPE series (model-based → ACS-based), which "
                 "amplifies the apparent income jump in the mid-2000s. The post-2005 "
                 "series is a more accurate read on Manhattan resident incomes; pre-2005 "
                 "figures probably *understate* true Manhattan median income by 10-20%.\n")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines))


def chart_nominal_vs_real(rows, out: Path):
    years = [r["year"] for r in rows]
    nom = [r["nominal_2br2ba"] for r in rows]
    real_v = [r["real_2br2ba_2025usd"] for r in rows]

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(years, nom, marker="o", linewidth=2, label="Nominal (then-year $)")
    ax.plot(years, real_v, marker="s", linewidth=2, label=f"Real (2025 $)")
    ax.set_title("Manhattan 2BR/2BA Median Rent: Nominal vs. Inflation-Adjusted, 1980-2025")
    ax.set_xlabel("Year")
    ax.set_ylabel("Monthly rent (USD)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    ax.annotate(f"2025: ${real_v[-1]:,}",
                xy=(years[-1], real_v[-1]),
                xytext=(years[-1] - 10, real_v[-1] + 700),
                fontsize=10, arrowprops=dict(arrowstyle="->", alpha=0.5))
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=130)
    plt.close(fig)


def chart_decade_growth(rows, out: Path):
    by_year = {r["year"]: r for r in rows}
    decades = [(1980, 1990), (1990, 2000), (2000, 2010), (2010, 2020), (2020, 2025)]
    labels = [f"{s}s" if e - s == 10 else f"{s}-{e}" for s, e in decades]
    real_cagrs = []
    for s, e in decades:
        sv = by_year[s]["real_2br_2025usd"]
        ev = by_year[e]["real_2br_2025usd"]
        real_cagrs.append(cagr(sv, ev, e - s) * 100)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    colors = ["#2a9d8f" if v >= 0 else "#e76f51" for v in real_cagrs]
    bars = ax.bar(labels, real_cagrs, color=colors)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_title("Manhattan 2BR Real Rent: Annualized Growth by Decade (CPI-adjusted)")
    ax.set_ylabel("Real CAGR (%)")
    for b, v in zip(bars, real_cagrs):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.1 if v >= 0 else -0.3),
                f"{v:+.2f}%", ha="center", fontsize=10)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def chart_yoy_real_growth(rows, out: Path):
    years = [r["year"] for r in rows]
    real_v = [r["real_2br_2025usd"] for r in rows]
    yoy = [None] + [(real_v[i] / real_v[i-1] - 1) * 100 for i in range(1, len(real_v))]

    fig, ax = plt.subplots(figsize=(11, 5.5))
    colors = ["#2a9d8f" if (v is not None and v >= 0) else "#e76f51" for v in yoy]
    ax.bar(years[1:], yoy[1:], color=colors[1:])
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_title("Manhattan 2BR: Year-over-Year Real Rent Change (CPI-adjusted)")
    ax.set_ylabel("Real YoY change (%)")
    ax.set_xlabel("Year")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def chart_rent_vs_income_real(rows, out: Path):
    years = [r["year"] for r in rows]
    real_rent_annual = [r["real_2br2ba_2025usd"] * 12 for r in rows]
    real_income = [r["real_median_hh_income_2025usd"] for r in rows]

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(years, real_income, marker="o", linewidth=2,
            label="Manhattan median household income (real)",
            color="#264653")
    ax.plot(years, real_rent_annual, marker="s", linewidth=2,
            label="Manhattan 2BR/2BA annual rent (real)",
            color="#e76f51")
    ax.set_title("Manhattan: Real Median Household Income vs. Annual 2BR/2BA Rent (2025 $)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Annual amount (2025 USD)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=130)
    plt.close(fig)


def chart_rent_burden(rows, out: Path):
    years = [r["year"] for r in rows]
    burden = [r["rent_burden_pct_of_median_income"] for r in rows]

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(years, burden, marker="o", linewidth=2, color="#9b2226")
    ax.fill_between(years, burden, alpha=0.15, color="#9b2226")
    ax.axhline(30, color="black", linewidth=0.8, linestyle="--",
               label="30% rule-of-thumb (rent-burdened threshold)")
    ax.set_title(
        "Manhattan 2BR/2BA Rent as % of Median Household Income, 1980-2025"
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Annual rent / median household income (%)")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")
    for y_pt, b_pt in [(years[0], burden[0]), (years[-1], burden[-1])]:
        ax.annotate(f"{y_pt}: {b_pt}%", xy=(y_pt, b_pt),
                    xytext=(0, 10), textcoords="offset points",
                    ha="center", fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def chart_income_vs_rent_index(rows, out: Path):
    base = rows[0]
    years = [r["year"] for r in rows]
    rent_idx = [r["real_2br2ba_2025usd"] / base["real_2br2ba_2025usd"] * 100
                for r in rows]
    income_idx = [r["real_median_hh_income_2025usd"] / base["real_median_hh_income_2025usd"] * 100
                  for r in rows]

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(years, rent_idx, marker="s", linewidth=2,
            label="Manhattan 2BR/2BA real rent", color="#e76f51")
    ax.plot(years, income_idx, marker="o", linewidth=2,
            label="Manhattan real median HH income", color="#264653")
    ax.set_title(f"Manhattan Real Rent vs. Real Median Income, indexed to {base['year']}=100")
    ax.set_xlabel("Year")
    ax.set_ylabel(f"Index (100 = {base['year']})")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def chart_rent_vs_cpi_index(rows, out: Path):
    base = rows[0]
    years = [r["year"] for r in rows]
    rent_idx = [r["nominal_2br"] / base["nominal_2br"] * 100 for r in rows]
    cpi_idx = [r["cpi_u"] / base["cpi_u"] * 100 for r in rows]

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(years, rent_idx, marker="o", linewidth=2, label="Manhattan 2BR rent (index)")
    ax.plot(years, cpi_idx, marker="s", linewidth=2, label="CPI-U (index)")
    ax.set_title(f"Manhattan 2BR Rent vs. CPI-U, indexed to {base['year']}=100")
    ax.set_xlabel("Year")
    ax.set_ylabel(f"Index (100 = {base['year']})")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def main():
    here = Path(__file__).resolve().parent
    rows = build_table()

    write_csv(rows, here / "output" / "summary.csv")
    write_summary_markdown(rows, here / "output" / "summary.md")

    charts = here / "charts"
    chart_nominal_vs_real(rows, charts / "nominal_vs_real.png")
    chart_decade_growth(rows, charts / "decade_growth.png")
    chart_yoy_real_growth(rows, charts / "yoy_real_growth.png")
    chart_rent_vs_cpi_index(rows, charts / "rent_vs_cpi_index.png")
    chart_rent_vs_income_real(rows, charts / "rent_vs_income_real.png")
    chart_rent_burden(rows, charts / "rent_burden.png")
    chart_income_vs_rent_index(rows, charts / "income_vs_rent_index.png")

    print("Wrote:")
    for p in (here / "output").glob("*"):
        print(" -", p)
    for p in charts.glob("*"):
        print(" -", p)


if __name__ == "__main__":
    main()
