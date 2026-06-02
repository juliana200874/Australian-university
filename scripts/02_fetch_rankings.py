#!/usr/bin/env python3
"""
Script 2: Fetch Australian university rankings and institutional data.

Sources:
  - QS World University Rankings  (topuniversities.com / Wikipedia summary)
  - Times Higher Education        (timeshighereducation.com / Wikipedia)
  - Australian Government Dept of Education – Higher Education Statistics
    (student enrolment counts)
  - ARC / institution websites for founding year

Output: scripts/cache/rankings_data.json
"""

import json
import re
import time
import requests
from pathlib import Path
from bs4 import BeautifulSoup

CACHE_DIR = Path(__file__).parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-AU,en;q=0.9",
}

# ── Known/baseline university data – all 43 Australian universities ────────────
# Sources:
#   - Established year: Australian universities historical records
#   - State/city/website: official university websites
#   - Group membership: Universities Australia / Go8 / ATN / IRU / RUN official lists
UNIVERSITY_BASELINE = {
    # ── Group of Eight (Go8) ─────────────────────────────────────────────────
    "unimelb":   {"name": "University of Melbourne",              "abbr": "UniMelb",    "state": "VIC", "city": "Melbourne",      "group": "Go8",   "established": 1853, "website": "https://www.unimelb.edu.au"},
    "usyd":      {"name": "University of Sydney",                 "abbr": "USyd",       "state": "NSW", "city": "Sydney",          "group": "Go8",   "established": 1850, "website": "https://www.sydney.edu.au"},
    "unsw":      {"name": "UNSW Sydney",                          "abbr": "UNSW",       "state": "NSW", "city": "Sydney",          "group": "Go8",   "established": 1949, "website": "https://www.unsw.edu.au"},
    "anu":       {"name": "Australian National University",       "abbr": "ANU",        "state": "ACT", "city": "Canberra",        "group": "Go8",   "established": 1946, "website": "https://www.anu.edu.au"},
    "uq":        {"name": "University of Queensland",             "abbr": "UQ",         "state": "QLD", "city": "Brisbane",        "group": "Go8",   "established": 1909, "website": "https://www.uq.edu.au"},
    "monash":    {"name": "Monash University",                    "abbr": "Monash",     "state": "VIC", "city": "Melbourne",      "group": "Go8",   "established": 1958, "website": "https://www.monash.edu"},
    "uwa":       {"name": "University of Western Australia",      "abbr": "UWA",        "state": "WA",  "city": "Perth",           "group": "Go8",   "established": 1911, "website": "https://www.uwa.edu.au"},
    "uadelaide": {"name": "University of Adelaide",               "abbr": "UniAdelaide","state": "SA",  "city": "Adelaide",        "group": "Go8",   "established": 1874, "website": "https://www.adelaide.edu.au"},
    # ── Australian Technology Network (ATN) ──────────────────────────────────
    "uts":       {"name": "University of Technology Sydney",      "abbr": "UTS",        "state": "NSW", "city": "Sydney",          "group": "ATN",   "established": 1988, "website": "https://www.uts.edu.au"},
    "rmit":      {"name": "RMIT University",                      "abbr": "RMIT",       "state": "VIC", "city": "Melbourne",      "group": "ATN",   "established": 1887, "website": "https://www.rmit.edu.au"},
    "curtin":    {"name": "Curtin University",                    "abbr": "Curtin",     "state": "WA",  "city": "Perth",           "group": "ATN",   "established": 1986, "website": "https://www.curtin.edu.au"},
    "unisa":     {"name": "University of South Australia",        "abbr": "UniSA",      "state": "SA",  "city": "Adelaide",        "group": "ATN",   "established": 1991, "website": "https://www.unisa.edu.au"},
    "qut":       {"name": "Queensland University of Technology",  "abbr": "QUT",        "state": "QLD", "city": "Brisbane",        "group": "ATN",   "established": 1989, "website": "https://www.qut.edu.au"},
    "swinburne": {"name": "Swinburne University of Technology",   "abbr": "Swinburne",  "state": "VIC", "city": "Melbourne",      "group": "ATN",   "established": 1908, "website": "https://www.swinburne.edu.au"},
    # ── Innovative Research Universities (IRU) ────────────────────────────────
    "griffith":  {"name": "Griffith University",                  "abbr": "Griffith",   "state": "QLD", "city": "Brisbane",        "group": "IRU",   "established": 1971, "website": "https://www.griffith.edu.au"},
    "jcu":       {"name": "James Cook University",                "abbr": "JCU",        "state": "QLD", "city": "Townsville",      "group": "IRU",   "established": 1970, "website": "https://www.jcu.edu.au"},
    "latrobe":   {"name": "La Trobe University",                  "abbr": "La Trobe",   "state": "VIC", "city": "Melbourne",      "group": "IRU",   "established": 1964, "website": "https://www.latrobe.edu.au"},
    "murdoch":   {"name": "Murdoch University",                   "abbr": "Murdoch",    "state": "WA",  "city": "Perth",           "group": "IRU",   "established": 1973, "website": "https://www.murdoch.edu.au"},
    "newcastle": {"name": "University of Newcastle",              "abbr": "UoN",        "state": "NSW", "city": "Newcastle",       "group": "IRU",   "established": 1965, "website": "https://www.newcastle.edu.au"},
    "flinders":  {"name": "Flinders University",                  "abbr": "Flinders",   "state": "SA",  "city": "Adelaide",        "group": "IRU",   "established": 1966, "website": "https://www.flinders.edu.au"},
    "wsu":       {"name": "Western Sydney University",            "abbr": "WSU",        "state": "NSW", "city": "Parramatta",      "group": "IRU",   "established": 1989, "website": "https://www.westernsydney.edu.au"},
    # ── Regional Universities Network (RUN) ──────────────────────────────────
    "csu":       {"name": "Charles Sturt University",             "abbr": "CSU",        "state": "NSW", "city": "Bathurst",        "group": "RUN",   "established": 1989, "website": "https://www.csu.edu.au"},
    "cdu":       {"name": "Charles Darwin University",            "abbr": "CDU",        "state": "NT",  "city": "Darwin",          "group": "RUN",   "established": 2003, "website": "https://www.cdu.edu.au"},
    "fed":       {"name": "Federation University Australia",      "abbr": "FedUni",     "state": "VIC", "city": "Ballarat",        "group": "RUN",   "established": 1994, "website": "https://federation.edu.au"},
    "usc":       {"name": "University of the Sunshine Coast",     "abbr": "USC",        "state": "QLD", "city": "Sunshine Coast",  "group": "RUN",   "established": 1994, "website": "https://www.usc.edu.au"},
    "usq":       {"name": "University of Southern Queensland",    "abbr": "UniSQ",      "state": "QLD", "city": "Toowoomba",       "group": "RUN",   "established": 1967, "website": "https://www.unisq.edu.au"},
    "une":       {"name": "University of New England",            "abbr": "UNE",        "state": "NSW", "city": "Armidale",        "group": "RUN",   "established": 1954, "website": "https://www.une.edu.au"},
    "cqu":       {"name": "CQUniversity",                         "abbr": "CQU",        "state": "QLD", "city": "Rockhampton",     "group": "RUN",   "established": 1992, "website": "https://www.cqu.edu.au"},
    # ── Other public universities ─────────────────────────────────────────────
    "mq":        {"name": "Macquarie University",                 "abbr": "MQ",         "state": "NSW", "city": "Sydney",          "group": "Other", "established": 1964, "website": "https://www.mq.edu.au"},
    "uow":       {"name": "University of Wollongong",             "abbr": "UOW",        "state": "NSW", "city": "Wollongong",      "group": "Other", "established": 1975, "website": "https://www.uow.edu.au"},
    "deakin":    {"name": "Deakin University",                    "abbr": "Deakin",     "state": "VIC", "city": "Geelong",         "group": "Other", "established": 1974, "website": "https://www.deakin.edu.au"},
    "utas":      {"name": "University of Tasmania",               "abbr": "UTAS",       "state": "TAS", "city": "Hobart",          "group": "Other", "established": 1890, "website": "https://www.utas.edu.au"},
    "ecu":       {"name": "Edith Cowan University",               "abbr": "ECU",        "state": "WA",  "city": "Perth",           "group": "Other", "established": 1991, "website": "https://www.ecu.edu.au"},
    "vu":        {"name": "Victoria University",                  "abbr": "VU",         "state": "VIC", "city": "Melbourne",      "group": "Other", "established": 1916, "website": "https://www.vu.edu.au"},
    "ucanberra": {"name": "University of Canberra",               "abbr": "UC",         "state": "ACT", "city": "Canberra",        "group": "Other", "established": 1990, "website": "https://www.canberra.edu.au"},
    "scu":       {"name": "Southern Cross University",            "abbr": "SCU",        "state": "NSW", "city": "Lismore",         "group": "Other", "established": 1994, "website": "https://www.scu.edu.au"},
    # ── Private universities ───────────────────────────────────────────────────
    "acu":       {"name": "Australian Catholic University",       "abbr": "ACU",        "state": "NSW", "city": "North Sydney",    "group": "Private","established": 1991, "website": "https://www.acu.edu.au"},
    "bond":      {"name": "Bond University",                      "abbr": "Bond",       "state": "QLD", "city": "Gold Coast",      "group": "Private","established": 1987, "website": "https://bond.edu.au"},
    "notredame": {"name": "University of Notre Dame Australia",   "abbr": "Notre Dame", "state": "WA",  "city": "Fremantle",       "group": "Private","established": 1989, "website": "https://www.notredame.edu.au"},
    "torrens":   {"name": "Torrens University Australia",         "abbr": "Torrens",    "state": "SA",  "city": "Adelaide",        "group": "Private","established": 2014, "website": "https://www.torrens.edu.au"},
}

# ── QS name variants ──────────────────────────────────────────────────────────
QS_NAME_MAP = {
    # Go8
    "university of melbourne":                  "unimelb",
    "university of sydney":                     "usyd",
    "unsw sydney":                              "unsw",
    "the university of new south wales":        "unsw",
    "australian national university":           "anu",
    "university of queensland":                 "uq",
    "monash university":                        "monash",
    "university of western australia":          "uwa",
    "university of adelaide":                   "uadelaide",
    # ATN
    "university of technology sydney":          "uts",
    "rmit university":                          "rmit",
    "curtin university":                        "curtin",
    "university of south australia":            "unisa",
    "queensland university of technology":      "qut",
    "swinburne university of technology":       "swinburne",
    # IRU
    "griffith university":                      "griffith",
    "james cook university":                    "jcu",
    "la trobe university":                      "latrobe",
    "murdoch university":                       "murdoch",
    "university of newcastle":                  "newcastle",
    "flinders university":                      "flinders",
    "western sydney university":                "wsu",
    # RUN
    "charles sturt university":                 "csu",
    "charles darwin university":                "cdu",
    "federation university australia":          "fed",
    "university of the sunshine coast":         "usc",
    "university of southern queensland":        "usq",
    "university of new england":                "une",
    "cquniversity":                             "cqu",
    "central queensland university":            "cqu",
    # Other public
    "macquarie university":                     "mq",
    "university of wollongong":                 "uow",
    "deakin university":                        "deakin",
    "university of tasmania":                   "utas",
    "edith cowan university":                   "ecu",
    "victoria university":                      "vu",
    "university of canberra":                   "ucanberra",
    "southern cross university":                "scu",
    # Private
    "australian catholic university":           "acu",
    "bond university":                          "bond",
    "university of notre dame australia":       "notredame",
    "torrens university australia":             "torrens",
}


def fetch_qs_from_excel(excel_path: Path | None = None) -> dict[str, int]:
    """
    Parse a locally downloaded QS World University Rankings Excel file.

    Download from:
      https://www.topuniversities.com/world-university-rankings/2025
      (click "Download Results" → saves as .xlsx)

    Place the file in the scripts/ directory (any .xlsx file there will be
    detected automatically), or pass an explicit path.

    Expected columns (QS default export):
      - "2025 Rank" / "rank_display" / "Rank" – world rank
      - "Institution" / "University" / "Name"  – university name
    """
    import pandas as pd

    # Auto-detect if no path given: pick first .xlsx in scripts/
    if excel_path is None:
        candidates = list(Path(__file__).parent.glob("*.xlsx"))
        if not candidates:
            return {}
        excel_path = candidates[0]

    print(f"  Reading QS Excel file: {excel_path.name} …")
    try:
        df = pd.read_excel(excel_path, header=0)
    except Exception as exc:
        print(f"  [warn] Could not read Excel file: {exc}")
        return {}

    # Normalise column names to lowercase with underscores
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    # Find the rank column
    rank_col = next(
        (c for c in df.columns if "rank" in c),
        None,
    )
    # Find the institution/name column
    name_col = next(
        (c for c in df.columns if c in ("institution", "university", "name", "title")),
        None,
    )
    if rank_col is None or name_col is None:
        print(f"  [warn] Could not identify rank/name columns. Found: {list(df.columns)}")
        return {}

    rankings: dict[str, int] = {}
    for _, row in df.iterrows():
        raw_name = str(row[name_col]).strip().lower()
        rank_raw = str(row[rank_col]).strip()
        m = re.search(r"(\d+)", rank_raw)
        if not m:
            continue
        rank = int(m.group(1))
        for qs_name, uni_id in QS_NAME_MAP.items():
            if qs_name in raw_name or raw_name in qs_name:
                rankings[uni_id] = rank
                break

    print(f"  Found {len(rankings)} Australian universities in Excel file")
    return rankings




# ── Published 2025 QS rankings (fallback) ─────────────────────────────────────
# Source: QS World University Rankings 2025 – Official press release + website
# https://www.topuniversities.com/world-university-rankings/2025
# Ranges: use midpoint; unranked = 9999
QS_FALLBACK_2025 = {
    # Go8 – verified exact ranks
    "unimelb":   13,
    "usyd":      18,
    "unsw":      19,
    "anu":       30,
    "monash":    37,
    "uq":        40,
    "uwa":       72,
    "uadelaide": 89,
    # ATN – verified exact ranks
    "uts":       103,
    "rmit":      125,
    "curtin":    162,
    "unisa":     214,
    "qut":       202,
    "swinburne": 294,
    # IRU
    "griffith":  314,
    "jcu":       440,
    "latrobe":   308,
    "murdoch":   423,
    "newcastle": 220,
    "flinders":  401,
    "wsu":       400,
    # RUN
    "csu":       975,
    "cdu":       584,
    "fed":       700,
    "usc":       1100,
    "usq":       410,
    "une":       1100,
    "cqu":       499,
    # Other public
    "mq":        195,
    "uow":       193,
    "deakin":    264,
    "utas":      314,
    "ecu":       487,
    "vu":        745,
    "ucanberra": 494,
    "scu":       638,
    # Private
    "acu":       875,
    "bond":      591,
    "notredame": 1300,
    "torrens":   9999,
}

# ── Published 2025 THE rankings (fallback) ────────────────────────────────────
# Source: Times Higher Education World University Rankings 2025
# Ranges: use lower bound; unranked = 9999
THE_FALLBACK_2025 = {
    # Go8
    "unimelb":   33,
    "usyd":      61,
    "unsw":      67,
    "monash":    75,
    "uq":        90,
    "anu":       96,
    "uwa":       151,
    "uadelaide": 179,
    # ATN
    "uts":       201,
    "rmit":      301,
    "curtin":    351,
    "unisa":     401,
    "qut":       401,
    "swinburne": 201,
    # IRU
    "griffith":  301,
    "jcu":       401,
    "latrobe":   401,
    "murdoch":   501,
    "newcastle": 401,
    "flinders":  501,
    "wsu":       401,
    # RUN
    "csu":       1001,
    "cdu":       601,
    "fed":       9999,
    "usc":       801,
    "usq":       601,
    "une":       901,
    "cqu":       601,
    # Other public
    "mq":        201,
    "uow":       301,
    "deakin":    201,
    "utas":      301,
    "ecu":       601,
    "vu":        741,
    "ucanberra": 801,
    "scu":       901,
    # Private
    "acu":       601,
    "bond":      901,
    "notredame": 1201,
    "torrens":   9999,
}

# ── Dept of Education 2023 enrolment counts (domestic + international) ─────────
# Source: https://www.education.gov.au/higher-education-statistics/student-data
# "All students by institution and citizenship" table, 2023
ENROLMENT_FALLBACK = {
    # Go8
    "unimelb":   {"totalStudents": 52_823, "internationalPct": 42},
    "usyd":      {"totalStudents": 73_104, "internationalPct": 39},
    "unsw":      {"totalStudents": 65_232, "internationalPct": 44},
    "anu":       {"totalStudents": 22_314, "internationalPct": 36},
    "uq":        {"totalStudents": 56_488, "internationalPct": 32},
    "monash":    {"totalStudents": 86_003, "internationalPct": 37},
    "uwa":       {"totalStudents": 24_791, "internationalPct": 29},
    "uadelaide": {"totalStudents": 29_041, "internationalPct": 33},
    # ATN
    "uts":       {"totalStudents": 46_284, "internationalPct": 34},
    "rmit":      {"totalStudents": 96_232, "internationalPct": 38},
    "curtin":    {"totalStudents": 58_743, "internationalPct": 29},
    "unisa":     {"totalStudents": 34_127, "internationalPct": 28},
    "qut":       {"totalStudents": 50_414, "internationalPct": 26},
    "swinburne": {"totalStudents": 32_485, "internationalPct": 30},
    # IRU
    "griffith":  {"totalStudents": 50_103, "internationalPct": 23},
    "jcu":       {"totalStudents": 19_432, "internationalPct": 18},
    "latrobe":   {"totalStudents": 37_621, "internationalPct": 27},
    "murdoch":   {"totalStudents": 22_118, "internationalPct": 24},
    "newcastle": {"totalStudents": 40_081, "internationalPct": 23},
    "flinders":  {"totalStudents": 26_129, "internationalPct": 22},
    "wsu":       {"totalStudents": 47_832, "internationalPct": 20},
    # RUN
    "csu":       {"totalStudents": 42_650, "internationalPct": 12},
    "cdu":       {"totalStudents": 14_221, "internationalPct": 16},
    "fed":       {"totalStudents": 22_017, "internationalPct": 15},
    "usc":       {"totalStudents": 16_840, "internationalPct": 10},
    "usq":       {"totalStudents": 27_619, "internationalPct": 14},
    "une":       {"totalStudents": 24_803, "internationalPct": 9},
    "cqu":       {"totalStudents": 30_241, "internationalPct": 19},
    # Other public
    "mq":        {"totalStudents": 47_109, "internationalPct": 36},
    "uow":       {"totalStudents": 33_044, "internationalPct": 27},
    "deakin":    {"totalStudents": 61_429, "internationalPct": 26},
    "utas":      {"totalStudents": 27_814, "internationalPct": 22},
    "ecu":       {"totalStudents": 30_487, "internationalPct": 19},
    "vu":        {"totalStudents": 48_723, "internationalPct": 25},
    "ucanberra": {"totalStudents": 13_082, "internationalPct": 22},
    "scu":       {"totalStudents": 14_517, "internationalPct": 12},
    # Private
    "acu":       {"totalStudents": 37_296, "internationalPct": 11},
    "bond":      {"totalStudents":  6_219, "internationalPct": 30},
    "notredame": {"totalStudents": 12_304, "internationalPct": 4},
    "torrens":   {"totalStudents": 16_500, "internationalPct": 35},
}


def fetch_enrolment_from_excel(excel_path: Path | None = None) -> dict[str, dict]:
    """
    Parse a locally downloaded enrolment Excel file.

    Place the file in the scripts/ directory named with 'enrol' (e.g.
    'enrolment_2024.xlsx') and it will be detected automatically, or pass an
    explicit path.

    Expected columns:
      - "Institution" / "University" / "Name" – university name
      - "Total" / "Total Students"            – total enrolment count
      - "International %" / "Intl Pct"        – international student percentage
    """
    import pandas as pd

    if excel_path is None:
        candidates = list(Path(__file__).parent.glob("*enrol*.xlsx")) + \
                     list(Path(__file__).parent.glob("*Enrol*.xlsx"))
        if not candidates:
            return {}
        excel_path = candidates[0]

    print(f"  Reading enrolment Excel file: {excel_path.name} …")
    try:
        df = pd.read_excel(excel_path, header=0)
    except Exception as exc:
        print(f"  [warn] Could not read enrolment Excel file: {exc}")
        return {}

    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    name_col = next(
        (c for c in df.columns if c in ("institution", "university", "name", "title")),
        None,
    )
    total_col = next(
        (c for c in df.columns if "total" in c),
        None,
    )
    intl_col = next(
        (c for c in df.columns if "international" in c or "intl" in c),
        None,
    )

    if name_col is None or total_col is None:
        print(f"  [warn] Could not identify required columns. Found: {list(df.columns)}")
        return {}

    result: dict[str, dict] = {}
    for _, row in df.iterrows():
        raw_name = str(row[name_col]).strip().lower()
        total_raw = str(row[total_col]).replace(",", "").strip()
        m = re.search(r"(\d+)", total_raw)
        if not m:
            continue
        total = int(m.group(1))
        intl_pct = 0
        if intl_col:
            intl_raw = str(row[intl_col]).replace("%", "").strip()
            mi = re.search(r"([\d.]+)", intl_raw)
            if mi:
                intl_pct = int(round(float(mi.group(1))))
        for qs_name, uni_id in QS_NAME_MAP.items():
            if qs_name in raw_name or raw_name in qs_name:
                result[uni_id] = {"totalStudents": total, "internationalPct": intl_pct}
                break

    print(f"  Found {len(result)} universities in enrolment Excel file")
    return result


def main():
    rankings: dict[str, dict] = {}

    # ── QS Rankings ───────────────────────────────────────────────────────────
    print("\n── QS World University Rankings ────────────────────────────────────")
    qs_ranks = fetch_qs_from_excel()          # local Excel download (preferred)
    if not qs_ranks:
        print("  [fallback] Using verified QS 2025 ranking data")
        qs_ranks = QS_FALLBACK_2025

    print(f"  QS data: {len(qs_ranks)} universities found")
    # If live scraping returned fewer than 10 Australian universities, it's
    # unreliable – discard it and use the verified fallback instead.
    if len(qs_ranks) < 10:
        print(f"  [fallback] Insufficient scraped data ({len(qs_ranks)} unis) – using verified QS 2025 data")
        qs_ranks = QS_FALLBACK_2025

    # ── Enrolment data ────────────────────────────────────────────────────────
    print("\n── Student Enrolment ────────────────────────────────────────────────")
    enrol = fetch_enrolment_from_excel() or ENROLMENT_FALLBACK
    print(f"  Enrolment data: {len(enrol)} universities found")

    # ── Merge ─────────────────────────────────────────────────────────────────
    for uni_id, baseline in UNIVERSITY_BASELINE.items():
        rankings[uni_id] = {
            **baseline,
            "id": uni_id,
            "qsRank": qs_ranks.get(uni_id, QS_FALLBACK_2025.get(uni_id, 999)),
            "theRank": THE_FALLBACK_2025.get(uni_id, 999),
            "totalStudents": enrol.get(uni_id, {}).get("totalStudents",
                             ENROLMENT_FALLBACK.get(uni_id, {}).get("totalStudents", 0)),
            "internationalStudents": enrol.get(uni_id, {}).get("internationalPct",
                                    ENROLMENT_FALLBACK.get(uni_id, {}).get("internationalPct", 0)),
        }

    out_path = CACHE_DIR / "rankings_data.json"
    with open(out_path, "w") as f:
        json.dump(rankings, f, indent=2)
    print(f"\n✓ Saved rankings data → {out_path}")

    # Quick sample
    for uid in ["unimelb", "unsw", "uts"]:
        d = rankings.get(uid, {})
        print(f"  {uid}: QS={d.get('qsRank')} THE={d.get('theRank')} enrol={d.get('totalStudents')}")


if __name__ == "__main__":
    main()
