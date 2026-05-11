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

from data import CPI_U, MANHATTAN_2BR_MEDIAN, TWO_BATH_PREMIUM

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
        rows.append({
            "year": y,
            "cpi_u": CPI_U[y],
            "nominal_2br": round(nominal_2br),
            "nominal_2br2ba": round(nominal_2br2ba),
            "real_2br_2025usd": round(real_2br),
            "real_2br2ba_2025usd": round(real_2br2ba),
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
    lines.append("| Decade | Start (real) | End (real) | Real CAGR |")
    lines.append("|---|---:|---:|---:|")
    for s, e, sv, ev, c in decade_rows:
        lines.append(f"| {s}-{e} | ${sv:,} | ${ev:,} | {c*100:+.2f}% |")
    lines.append("")

    lines.append("## Full annual table\n")
    lines.append("| Year | CPI-U | Nominal 2BR | Nominal 2BR/2BA | Real 2BR (2025$) | Real 2BR/2BA (2025$) |")
    lines.append("|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        lines.append(f"| {r['year']} | {r['cpi_u']:.1f} | ${r['nominal_2br']:,} | "
                     f"${r['nominal_2br2ba']:,} | ${r['real_2br_2025usd']:,} | "
                     f"${r['real_2br2ba_2025usd']:,} |")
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
    lines.append("> *2BR/2BA adjustment*: most reports publish 2BR medians without "
                 "splitting by bath count. We apply a 15% premium for 2BR/2BA, "
                 "calibrated from MNS doorman vs non-doorman spreads (2BA is "
                 "concentrated in newer doorman buildings).\n")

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

    print("Wrote:")
    for p in (here / "output").glob("*"):
        print(" -", p)
    for p in charts.glob("*"):
        print(" -", p)


if __name__ == "__main__":
    main()
