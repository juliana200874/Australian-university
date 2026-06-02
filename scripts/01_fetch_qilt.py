#!/usr/bin/env python3
"""
Script 1: Fetch Graduate Outcomes Survey (GOS) data from QILT
Source: https://www.qilt.edu.au/surveys/graduate-outcomes-survey-(gos)

Downloads the official QILT GOS National Report Tables (ZIP containing Excel files)
and extracts employment rates and median salaries by institution and broad field.

Output: scripts/cache/qilt_gos_data.json
"""

import os
import io
import json
import zipfile
import requests
import pandas as pd
from pathlib import Path

CACHE_DIR = Path(__file__).parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# ── QILT GOS public data download URLs ────────────────────────────────────────
# These are the official ZIP files containing Excel tables.
# Update these URLs when QILT releases a new year's data.
GOS_DOWNLOADS = {
    2024: "https://www.qilt.edu.au/docs/default-source/default-document-library/gos_2024_national_report_tables.zip",
    2023: "https://www.qilt.edu.au/docs/default-source/gos-docs/2023-gos/gos_2023_national_report_tables.zip",
    2022: "https://www.qilt.edu.au/docs/default-source/gos-docs/2022-gos/gos_2022_national_report_tables.zip",
    2021: "https://www.qilt.edu.au/docs/default-source/gos-docs/2021-gos/gos_2021_national_report_tables.zip",
    2020: "https://www.qilt.edu.au/docs/default-source/gos-docs/2020-gos/gos_2020_national_report_tables.zip",
}

# ── ASCED broad field → our fieldId mapping ───────────────────────────────────
# QILT uses the Australian Standard Classification of Education (ASCED) fields.
FIELD_MAP = {
    "Natural and Physical Sciences":            "science",
    "Information Technology":                   "it",
    "Engineering and Related Technologies":     "engineering",
    "Architecture and Building":                "architecture",
    "Agriculture, Environmental and Related Studies": "agriculture",
    "Health":                                   "medicine",
    "Education":                                "education",
    "Management and Commerce":                  "business",
    "Society and Culture":                      "arts",
    "Creative Arts":                            "creative",
    "Law":                                      "law",
    "Psychology":                               "psychology",
    "Nursing":                                  "nursing",
    # aggregated variants sometimes used in tables
    "Health and Related Fields":                "medicine",
    "Mixed Field Programmes":                   None,
    "Food, Hospitality and Personal Services":  None,
}

# ── University name → our university id mapping ───────────────────────────────
UNIVERSITY_MAP = {
    "The University of Melbourne":              "unimelb",
    "University of Melbourne":                  "unimelb",
    "The University of Sydney":                 "usyd",
    "University of Sydney":                     "usyd",
    "UNSW Sydney":                              "unsw",
    "The University of New South Wales":        "unsw",
    "Australian National University":           "anu",
    "The Australian National University":       "anu",
    "The University of Queensland":             "uq",
    "University of Queensland":                 "uq",
    "Monash University":                        "monash",
    "The University of Western Australia":      "uwa",
    "University of Western Australia":          "uwa",
    "The University of Adelaide":               "uadelaide",
    "University of Adelaide":                   "uadelaide",
    "University of Technology Sydney":          "uts",
    "RMIT University":                          "rmit",
    "Curtin University":                        "curtin",
    "University of South Australia":            "unisa",
    "Queensland University of Technology":      "qut",
    "Macquarie University":                     "mq",
    "University of Wollongong":                 "uow",
    "University of Newcastle":                  "newcastle",
    "Deakin University":                        "deakin",
    "La Trobe University":                      "latrobe",
    "Griffith University":                      "griffith",
    "Flinders University":                      "flinders",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def download_zip(year: int, url: str) -> bytes | None:
    """Download a GOS ZIP file, using a local cache to avoid repeated downloads."""
    cache_path = CACHE_DIR / f"gos_{year}_tables.zip"
    if cache_path.exists():
        print(f"  [cache] gos_{year}_tables.zip already downloaded")
        return cache_path.read_bytes()

    print(f"  Downloading {year} GOS tables from QILT …", end=" ", flush=True)
    try:
        r = requests.get(url, headers=HEADERS, timeout=60)
        r.raise_for_status()
        cache_path.write_bytes(r.content)
        print(f"done ({len(r.content) // 1024} KB)")
        return r.content
    except Exception as exc:
        print(f"FAILED ({exc})")
        return None


def find_employment_sheet(xls: pd.ExcelFile) -> str | None:
    """Return the sheet name most likely to contain employment-by-field data."""
    keywords = ["employment", "employ", "labour", "labor", "outcome"]
    for name in xls.sheet_names:
        if any(k in name.lower() for k in keywords):
            return name
    return None


def find_salary_sheet(xls: pd.ExcelFile) -> str | None:
    keywords = ["salary", "wage", "earning", "income", "remuneration"]
    for name in xls.sheet_names:
        if any(k in name.lower() for k in keywords):
            return name
    return None


def clean_pct(val) -> float | None:
    """Convert a percentage cell (e.g. '87.3' or '87.3%') to a float 0-100."""
    if pd.isna(val):
        return None
    s = str(val).strip().replace("%", "").replace(",", ".")
    try:
        return round(float(s), 1)
    except ValueError:
        return None


def clean_salary(val) -> int | None:
    """Convert a salary cell to an integer."""
    if pd.isna(val):
        return None
    s = str(val).strip().replace("$", "").replace(",", "").replace(" ", "")
    try:
        return int(float(s))
    except ValueError:
        return None


def parse_gos_zip(year: int, raw: bytes) -> dict:
    """
    Extract employment rate and median salary data from the GOS ZIP.

    Returns a nested dict:
      result[uni_id][field_id] = {"employmentRate": float, "medianSalary": int}
    """
    result: dict[str, dict[str, dict]] = {}

    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile:
        print(f"  [warn] {year}: not a valid ZIP — skipping")
        return result

    excel_files = [n for n in zf.namelist() if n.lower().endswith((".xlsx", ".xls"))]
    if not excel_files:
        print(f"  [warn] {year}: no Excel files found in ZIP")
        return result

    print(f"  Parsing {year} tables ({len(excel_files)} Excel files) …")

    for fname in excel_files:
        try:
            xls = pd.ExcelFile(io.BytesIO(zf.read(fname)))
        except Exception as exc:
            print(f"    [warn] cannot open {fname}: {exc}")
            continue

        # ── Try to find employment/salary sheets ──────────────────────────
        sheets_to_try = xls.sheet_names
        for sheet in sheets_to_try:
            try:
                df = pd.read_excel(xls, sheet_name=sheet, header=None)
            except Exception:
                continue

            # Convert to string for keyword scanning
            df_str = df.astype(str)
            text_lower = df_str.to_string().lower()

            has_employ = "employment" in text_lower or "employ" in text_lower
            has_salary = "salary" in text_lower or "median" in text_lower
            has_field  = "field" in text_lower or "asced" in text_lower
            has_uni    = any(u.lower() in text_lower for u in list(UNIVERSITY_MAP.keys())[:5])

            if not (has_employ or has_salary):
                continue
            if not (has_field or has_uni):
                continue

            # ── Attempt to locate header row ──────────────────────────────
            header_row = None
            for i, row in df.iterrows():
                row_str = " ".join(str(c) for c in row).lower()
                if ("university" in row_str or "institution" in row_str) and \
                   ("field" in row_str or "study area" in row_str or "employment" in row_str):
                    header_row = i
                    break

            if header_row is None:
                continue

            df.columns = df.iloc[header_row]
            df = df.iloc[header_row + 1:].reset_index(drop=True)
            df.columns = [str(c).strip() for c in df.columns]

            # ── Find relevant columns ─────────────────────────────────────
            uni_col = next(
                (c for c in df.columns if "institution" in c.lower() or "university" in c.lower()), None
            )
            field_col = next(
                (c for c in df.columns if "field" in c.lower() or "study area" in c.lower()), None
            )
            employ_col = next(
                (c for c in df.columns
                 if "full-time employment" in c.lower() or "full time employment" in c.lower()
                 or ("employment" in c.lower() and "overall" not in c.lower()
                     and "further" not in c.lower())), None
            )
            salary_col = next(
                (c for c in df.columns
                 if "median" in c.lower() and "salary" in c.lower()), None
            ) or next(
                (c for c in df.columns if "salary" in c.lower()), None
            )

            if not (uni_col and field_col and (employ_col or salary_col)):
                continue

            for _, row in df.iterrows():
                uni_raw   = str(row.get(uni_col, "")).strip()
                field_raw = str(row.get(field_col, "")).strip()

                uni_id   = UNIVERSITY_MAP.get(uni_raw)
                field_id = FIELD_MAP.get(field_raw)

                if not uni_id or not field_id:
                    continue

                if uni_id not in result:
                    result[uni_id] = {}
                if field_id not in result[uni_id]:
                    result[uni_id][field_id] = {}

                if employ_col:
                    rate = clean_pct(row.get(employ_col))
                    if rate is not None:
                        result[uni_id][field_id]["employmentRate"] = rate

                if salary_col:
                    sal = clean_salary(row.get(salary_col))
                    if sal is not None:
                        result[uni_id][field_id]["medianSalary"] = sal

    return result


def main():
    all_years: dict[int, dict] = {}

    for year, url in sorted(GOS_DOWNLOADS.items()):
        print(f"\n── Year {year} ────────────────────────────────")
        raw = download_zip(year, url)
        if raw:
            data = parse_gos_zip(year, raw)
            if data:
                all_years[year] = data
                print(f"  Extracted data for {sum(len(v) for v in data.values())} institution×field pairs")
            else:
                print(f"  [warn] No structured data extracted for {year}")
        else:
            print(f"  [warn] Could not download {year} data")

    out_path = CACHE_DIR / "qilt_gos_data.json"
    with open(out_path, "w") as f:
        json.dump(all_years, f, indent=2)
    print(f"\n✓ Saved QILT GOS data → {out_path}")

    # Print a quick summary
    if all_years:
        latest_year = max(all_years.keys())
        latest = all_years[latest_year]
        print(f"\nSample data ({latest_year}):")
        for uni_id, fields in list(latest.items())[:3]:
            for field_id, vals in list(fields.items())[:2]:
                print(f"  {uni_id} / {field_id}: {vals}")


if __name__ == "__main__":
    main()
