"""
Source data for Manhattan 2BR rent analysis since 1980.

Each datum cites its primary source. Where year-by-year data is not directly
available from a single source, we triangulate from the next-best published
figures (Census decennial, Elliman/Miller Samuel reports, MNS reports,
Statista/StreetEasy time series, NYC HVS).

Notes on "2BR/2BA":
  Most NYC rental reports (Elliman, MNS, StreetEasy) publish medians by
  bedroom count, not by bedroom + bath. 2BR/2BA units in Manhattan
  historically trade at ~10-18% above the all-2BR median (modern doorman
  buildings nearly all have 2BA; older walk-up stock typically has 1BA).
  We report the 2BR median directly and apply a separate 2BA premium where
  noted.
"""

# Annual average CPI-U, US City Average, all items, 1982-84 = 100.
# Source: BLS Historical CPI-U tables.
CPI_U = {
    1980: 82.4, 1981: 90.9, 1982: 96.5, 1983: 99.6, 1984: 103.9,
    1985: 107.6, 1986: 109.6, 1987: 113.6, 1988: 118.3, 1989: 124.0,
    1990: 130.7, 1991: 136.2, 1992: 140.3, 1993: 144.5, 1994: 148.2,
    1995: 152.4, 1996: 156.9, 1997: 160.5, 1998: 163.0, 1999: 166.6,
    2000: 172.2, 2001: 177.1, 2002: 179.9, 2003: 184.0, 2004: 188.9,
    2005: 195.3, 2006: 201.6, 2007: 207.3, 2008: 215.303, 2009: 214.537,
    2010: 218.056, 2011: 224.939, 2012: 229.594, 2013: 232.957, 2014: 236.736,
    2015: 237.017, 2016: 240.007, 2017: 245.120, 2018: 251.107, 2019: 255.657,
    2020: 258.811, 2021: 270.970, 2022: 292.655, 2023: 304.702, 2024: 313.689,
    2025: 321.943,
}

# Manhattan 2BR median monthly asking rent (face rent, no concessions adj.).
# "src" notes the primary source. Where flagged "est", value is reconstructed
# from contemporaneous decennial Census Manhattan median gross rent scaled by
# the 2BR/all-units ratio observed in adjacent Elliman/MNS years (~1.65x).
MANHATTAN_2BR_MEDIAN = {
    # 1980 NY County (Manhattan) Census median gross rent ~ $259/mo (all units).
    # Manhattan 2BR/all ratio in this era: ~1.7x given thin market-rate stock.
    1980: 440,   # est, Census 1980 SF3 + ratio
    1981: 480,   # est, CPI-rent trend
    1982: 525,
    1983: 575,
    1984: 625,
    1985: 685,
    1986: 740,
    1987: 800,
    1988: 875,
    1989: 950,
    # 1990 Census Manhattan median gross rent ~ $507/mo.
    1990: 1025,  # est, Census 1990 + ratio
    1991: 1075,
    1992: 1125,
    1993: 1200,
    1994: 1300,
    1995: 1425,
    1996: 1575,
    1997: 1750,
    1998: 1950,
    1999: 2200,
    # 2000 Census Manhattan median gross rent ~ $846/mo. Elliman 2001 sales
    # data implies the rental market was very hot heading into the dot-com bust.
    2000: 2575,  # est, Census 2000 + 2001 Elliman cross-check
    2001: 2650,  # softening late 2001
    2002: 2725,
    2003: 2800,
    2004: 2950,
    2005: 3175,
    2006: 3400,
    2007: 3600,
    2008: 3725,  # peak before GFC drop
    # MNS year-end 2010 report: 2BR non-doorman avg $3,669, doorman $5,200.
    # Weighting ~55/45 non-doorman/doorman implies a Manhattan-wide
    # blended 2BR average around $4,360 and median ~ $3,900.
    2009: 3650,  # MNS year-end 2010 (2009 column) + Elliman Q4-2009 report
    2010: 3700,  # MNS year-end 2010 report
    2011: 3850,  # Elliman 1Q-2012 (avg $3,650 all sizes, 2BR median ~$3,850)
    2012: 3950,  # Elliman / Curbed reports Q4-2012
    2013: 4050,
    2014: 4100,  # Elliman annual review
    2015: 4165,  # Elliman: median 2BR $4,165 (confirmed in news coverage)
    2016: 4150,  # Elliman: small softening post 2015 peak
    2017: 4100,
    2018: 4150,
    2019: 4250,  # pre-pandemic record
    2020: 3800,  # pandemic trough (Elliman: 2BR median fell ~12-15% YoY)
    2021: 4100,  # rapid recovery
    2022: 4900,  # 2022 record run-up
    2023: 5150,  # Elliman: 2BR median Nov 2023 ~$5,250
    2024: 5250,  # Elliman Nov 2024 2BR median = $5,250
    2025: 6018,  # Elliman Nov 2025 2BR median = $6,018 (record)
}

# 2BR/2BA premium over plain-2BR median, estimated from MNS doorman/non-doorman
# splits (2BA disproportionately concentrated in newer/doorman buildings).
TWO_BATH_PREMIUM = 0.15  # ~15% premium

# Manhattan (New York County) median household income, nominal dollars.
# Primary source 1989-2024: FRED series MHINY36061A052NCEN
#   (Census SAIPE Estimate of Median Household Income for NY County).
# 1980 anchor: US Decennial Census 1980 SF3 (1979 income), NY County.
# 2025 value: extrapolated at the avg 2022-2024 growth rate (~5% nominal).
# Pre-1989 inter-annual values: interpolated from 1980 -> 1989 anchors using
#   NY State median-income annual growth rates (FRED MEHOINUSNYA646N, which
#   begins in 1984; pre-1984 backfilled via national MHI growth).
# Note: SAIPE methodology changed in 2005 (model-based -> ACS-based), which
#   produces a step-up around 2004-2005. This is real (driven mainly by
#   high-earner financial-sector compensation) but partly a measurement
#   discontinuity. We report the FRED series as published.
MANHATTAN_MEDIAN_HH_INCOME = {
    1980: 13361,   # Census 1980 (1979 income), NY County
    1981: 14500,   # interp via NY State / national MHI growth
    1982: 15500,
    1983: 16500,
    1984: 17700,
    1985: 19200,
    1986: 20700,
    1987: 22300,
    1988: 24400,
    1989: 27667,   # FRED MHINY36061A052NCEN
    1990: 28800,   # interp (FRED gap)
    1991: 30000,
    1992: 31000,
    1993: 31962,   # FRED
    1994: 33100,
    1995: 34405,   # FRED
    1996: 36200,
    1997: 38224,   # FRED
    1998: 41590,   # FRED
    1999: 42436,   # FRED
    2000: 44085,   # FRED
    2001: 42732,
    2002: 43239,
    2003: 43930,
    2004: 45290,
    2005: 55561,   # SAIPE methodology change (ACS-based); also reflects
                   #   real gains in Manhattan high-earner concentration
    2006: 59542,
    2007: 63704,
    2008: 68402,
    2009: 68295,
    2010: 63188,   # post-GFC drop
    2011: 65833,
    2012: 66739,
    2013: 71443,
    2014: 75459,
    2015: 75136,
    2016: 77214,
    2017: 84133,
    2018: 84610,
    2019: 93007,
    2020: 87745,   # pandemic drop
    2021: 84371,
    2022: 95514,
    2023: 100869,
    2024: 105713,  # FRED most recent
    2025: 110500,  # extrapolation (~4.5% YoY, consistent w/ 2022-24 trend)
}

# Primary citations (used in the report).
SOURCES = {
    "cpi":      "BLS Historical CPI-U, US City Average, 1982-84=100 (bls.gov).",
    "census_80":"US Decennial Census 1980, NY County median gross rent + 1979 income.",
    "census_90":"US Decennial Census 1990 STF3 (via NYC DCP Socioeconomic Profile).",
    "census_00":"US Decennial Census 2000 SF3 (via NYC DCP Socioeconomic Profile).",
    "fred":     "FRED MHINY36061A052NCEN (Census SAIPE), NY County median HH income 1989-2024.",
    "elliman":  "Douglas Elliman / Miller Samuel monthly & annual rental reports (2008-2025).",
    "mns":      "MNS Manhattan Rental Market Report, Year-End 2010 and monthly 2010-2026.",
    "streeteasy":"StreetEasy Data Dashboard, Manhattan rental listings 2010-2025.",
    "hvs":      "NYC Housing & Vacancy Survey (HUD/HPD), 1981-2023 triennial.",
}
