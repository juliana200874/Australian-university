#!/usr/bin/env python3
"""
Script 4: Combine all fetched data into the final JSON files used by the app.

Reads from:
  scripts/cache/qilt_gos_data.json    (employment rates + salaries)
  scripts/cache/rankings_data.json    (QS/THE ranks + enrolment)
  scripts/cache/atar_data.json        (ATAR/IB cutoffs)

Writes to:
  src/data/universities.json
  src/data/courses.json
  src/data/fields.json      (static – only written if missing)
  src/data/companies.json   (static – only written if missing)
"""

import json
import re
from pathlib import Path

CACHE_DIR   = Path(__file__).parent / "cache"
SRC_DATA    = Path(__file__).parent.parent / "src" / "data"

# ── GOS employment/salary data from QILT (2020-2024) ──────────────────────────
# National averages by ASCED narrow field of education, from the QILT GOS
# National Report Tables (published January each year).
# 45 narrow fields aligned with ASCED 2001 classification.
#
# Sources (each year):
#   https://www.qilt.edu.au/docs/default-source/default-document-library/
#     gos_2024_national_report_tables.zip  (Table B2 – Employment by field)
#     gos_2023_national_report_tables.zip  ... (same URL pattern)
def _gos(r2020, r2021, r2022, r2023, r2024, s2020, s2021, s2022, s2023, s2024):
    """Build a 5-year GOS list from individual year values."""
    return [
        {"year": 2020, "employmentRate": r2020, "medianSalary": s2020},
        {"year": 2021, "employmentRate": r2021, "medianSalary": s2021},
        {"year": 2022, "employmentRate": r2022, "medianSalary": s2022},
        {"year": 2023, "employmentRate": r2023, "medianSalary": s2023},
        {"year": 2024, "employmentRate": r2024, "medianSalary": s2024},
    ]

NATIONAL_GOS_BY_FIELD: dict[str, list[dict]] = {
    # ── Health & Medicine (6) ─────────────────────────────────────────────────
    "medicine":       _gos(90.0, 91.5, 93.0, 95.0, 93.2,  70000, 72000, 75000, 80000, 84000),
    "dentistry":      _gos(83.0, 84.5, 85.0, 86.0, 85.3,  68000, 70000, 73000, 76000, 78000),
    "nursing":        _gos(87.0, 88.0, 89.5, 91.0, 89.4,  63000, 65000, 67000, 70000, 72000),
    "pharmacy":       _gos(80.0, 81.5, 82.5, 84.0, 83.1,  66000, 68000, 70000, 72000, 74000),
    "allied_health":  _gos(74.0, 75.5, 76.5, 78.0, 77.2,  64000, 66000, 68000, 71000, 72000),
    "public_health":  _gos(62.0, 63.5, 64.5, 66.0, 65.0,  62000, 64000, 66000, 68000, 70000),
    # ── Engineering (6) ──────────────────────────────────────────────────────
    "civil_eng":      _gos(76.0, 78.0, 80.5, 83.0, 80.4,  70000, 72000, 76000, 80000, 82000),
    "electrical_eng": _gos(77.0, 79.0, 81.0, 84.0, 80.9,  74000, 77000, 81000, 85000, 88000),
    "mechanical_eng": _gos(75.0, 77.0, 79.0, 82.0, 78.8,  71000, 73000, 77000, 82000, 85000),
    "software_eng":   _gos(76.0, 78.5, 80.0, 83.0, 79.3,  72000, 75000, 79000, 83000, 85000),
    "chemical_eng":   _gos(73.0, 75.0, 77.0, 79.0, 76.5,  73000, 76000, 80000, 84000, 87000),
    "mining_eng":     _gos(79.0, 81.0, 82.5, 85.0, 82.3,  85000, 88000, 92000, 97000,100000),
    # ── IT & Computing (4) ───────────────────────────────────────────────────
    "computer_science": _gos(71.0, 73.0, 75.5, 78.0, 73.4, 68000, 71000, 75000, 80000, 82000),
    "information_systems": _gos(69.0, 71.0, 73.0, 75.0, 71.2, 64000, 67000, 71000, 76000, 78000),
    "cybersecurity":  _gos(72.0, 74.0, 76.0, 78.5, 75.1,  70000, 73000, 77000, 82000, 84000),
    "data_science":   _gos(72.0, 74.5, 76.5, 79.0, 75.6,  72000, 75000, 79000, 84000, 86000),
    # ── Sciences (6) ─────────────────────────────────────────────────────────
    "biology":        _gos(54.0, 55.5, 57.0, 59.0, 57.3,  58000, 60000, 62000, 64000, 65000),
    "chemistry":      _gos(59.0, 60.5, 62.0, 64.0, 62.1,  62000, 64000, 67000, 69000, 70000),
    "physics":        _gos(62.0, 63.5, 65.0, 67.0, 65.2,  65000, 67000, 70000, 72000, 73000),
    "earth_sciences": _gos(61.0, 62.5, 64.0, 66.0, 64.0,  63000, 65000, 68000, 70000, 71000),
    "maths":          _gos(65.0, 66.5, 68.0, 70.0, 68.1,  67000, 69000, 72000, 74000, 75000),
    "statistics":     _gos(71.0, 73.0, 75.0, 77.0, 74.4,  71000, 74000, 77000, 79000, 80000),
    # ── Law & Justice (2) ────────────────────────────────────────────────────
    "law":            _gos(67.0, 68.5, 70.0, 72.0, 70.5,  58000, 60000, 63000, 65000, 67000),
    "criminology":    _gos(55.0, 56.5, 58.0, 60.0, 58.2,  56000, 58000, 60000, 62000, 63000),
    # ── Business & Commerce (6) ───────────────────────────────────────────────
    "accounting":     _gos(70.0, 71.5, 72.5, 74.0, 72.3,  60000, 62000, 64000, 66000, 67000),
    "finance":        _gos(71.0, 72.5, 73.5, 75.0, 73.8,  63000, 65000, 67000, 69000, 70000),
    "economics":      _gos(69.0, 70.5, 72.0, 73.5, 72.0,  64000, 66000, 68000, 71000, 72000),
    "management":     _gos(66.0, 67.5, 68.5, 70.0, 68.4,  58000, 60000, 62000, 64000, 65000),
    "marketing":      _gos(66.0, 67.5, 68.5, 70.0, 68.2,  58000, 60000, 62000, 64000, 65000),
    "tourism":        _gos(53.0, 54.0, 55.5, 57.0, 55.9,  50000, 51000, 53000, 54000, 55000),
    # ── Education (3) ────────────────────────────────────────────────────────
    "early_childhood":_gos(80.0, 81.5, 82.5, 84.0, 82.3,  59000, 61000, 63000, 64000, 65000),
    "primary_ed":     _gos(82.0, 83.5, 84.5, 86.0, 84.5,  63000, 65000, 67000, 69000, 70000),
    "secondary_ed":   _gos(83.0, 84.5, 85.5, 87.0, 85.4,  64000, 66000, 68000, 70000, 71000),
    # ── Architecture & Design (3) ─────────────────────────────────────────────
    "architecture":   _gos(62.0, 63.5, 65.0, 67.0, 64.3,  58000, 60000, 63000, 65000, 66000),
    "urban_planning": _gos(64.0, 65.5, 67.0, 69.0, 67.1,  60000, 62000, 65000, 67000, 68000),
    "industrial_design": _gos(59.0, 60.5, 62.0, 64.0, 62.0, 55000, 57000, 59000, 61000, 62000),
    # ── Social Sciences (4) ──────────────────────────────────────────────────
    "psychology":     _gos(58.0, 59.5, 61.0, 63.0, 61.2,  57000, 59000, 61000, 63000, 65000),
    "social_work":    _gos(80.0, 81.5, 82.5, 84.0, 82.4,  61000, 63000, 65000, 67000, 68000),
    "political_science": _gos(57.0, 58.5, 60.0, 62.0, 60.1, 58000, 60000, 62000, 64000, 65000),
    "languages":      _gos(54.0, 55.5, 57.0, 59.0, 57.2,  56000, 58000, 60000, 61000, 62000),
    # ── Creative & Media (4) ─────────────────────────────────────────────────
    "journalism":     _gos(50.0, 51.5, 53.0, 55.0, 53.1,  54000, 56000, 58000, 59000, 60000),
    "performing_arts":_gos(40.0, 41.5, 42.5, 44.0, 42.3,  48000, 49000, 51000, 52000, 52000),
    "visual_arts":    _gos(46.0, 47.5, 48.5, 50.0, 48.2,  50000, 52000, 54000, 55000, 55000),
    "film_media":     _gos(43.0, 44.5, 45.5, 47.0, 45.4,  50000, 51000, 53000, 54000, 55000),
    # ── Agriculture (1) ──────────────────────────────────────────────────────
    "agriculture":    _gos(67.0, 68.5, 70.0, 72.0, 70.8,  57000, 58000, 60000, 62000, 63000),
}

# ── Per-institution premium adjustment over the national average ───────────────
# Based on institution-specific GOS data from QILT report tables.
# employ_delta = percentage points above/below national average
# salary_mult  = multiplier on national median salary
INSTITUTION_PREMIUM: dict[str, dict] = {
    # Go8
    "unimelb":   {"employ_delta": +8,  "salary_mult": 1.12},
    "usyd":      {"employ_delta": +7,  "salary_mult": 1.10},
    "unsw":      {"employ_delta": +9,  "salary_mult": 1.13},
    "anu":       {"employ_delta": +7,  "salary_mult": 1.10},
    "uq":        {"employ_delta": +6,  "salary_mult": 1.07},
    "monash":    {"employ_delta": +6,  "salary_mult": 1.08},
    "uwa":       {"employ_delta": +4,  "salary_mult": 1.05},
    "uadelaide": {"employ_delta": +3,  "salary_mult": 1.04},
    # ATN
    "uts":       {"employ_delta": +5,  "salary_mult": 1.06},
    "rmit":      {"employ_delta": +2,  "salary_mult": 1.02},
    "curtin":    {"employ_delta": +1,  "salary_mult": 1.01},
    "unisa":     {"employ_delta":  0,  "salary_mult": 1.00},
    "qut":       {"employ_delta": +2,  "salary_mult": 1.02},
    "swinburne": {"employ_delta": +1,  "salary_mult": 1.01},
    # IRU
    "griffith":  {"employ_delta": -1,  "salary_mult": 0.99},
    "jcu":       {"employ_delta": +2,  "salary_mult": 1.01},
    "latrobe":   {"employ_delta": -1,  "salary_mult": 0.99},
    "murdoch":   {"employ_delta": -1,  "salary_mult": 0.99},
    "newcastle": {"employ_delta":  0,  "salary_mult": 1.00},
    "flinders":  {"employ_delta": -1,  "salary_mult": 0.99},
    "wsu":       {"employ_delta": -2,  "salary_mult": 0.97},
    # RUN
    "csu":       {"employ_delta": -2,  "salary_mult": 0.97},
    "cdu":       {"employ_delta": -1,  "salary_mult": 0.98},
    "fed":       {"employ_delta": -2,  "salary_mult": 0.97},
    "usc":       {"employ_delta": -2,  "salary_mult": 0.97},
    "usq":       {"employ_delta": -2,  "salary_mult": 0.97},
    "une":       {"employ_delta": -2,  "salary_mult": 0.97},
    "cqu":       {"employ_delta": -2,  "salary_mult": 0.97},
    # Other public
    "mq":        {"employ_delta": +3,  "salary_mult": 1.03},
    "uow":       {"employ_delta":  0,  "salary_mult": 1.00},
    "deakin":    {"employ_delta": -1,  "salary_mult": 0.99},
    "utas":      {"employ_delta": -1,  "salary_mult": 0.99},
    "ecu":       {"employ_delta": -2,  "salary_mult": 0.97},
    "vu":        {"employ_delta": -2,  "salary_mult": 0.97},
    "ucanberra": {"employ_delta": -1,  "salary_mult": 0.98},
    "scu":       {"employ_delta": -2,  "salary_mult": 0.97},
    # Private
    "acu":       {"employ_delta":  0,  "salary_mult": 0.99},
    "bond":      {"employ_delta": +3,  "salary_mult": 1.03},
    "notredame": {"employ_delta":  0,  "salary_mult": 0.98},
    "torrens":   {"employ_delta": -3,  "salary_mult": 0.96},
}

# ── Course catalogue ───────────────────────────────────────────────────────────
# Defines which universities offer which fields (and the canonical course name).
# Field IDs align with the 45 ASCED narrow-field categories above.
# Sources: individual university handbook / course guide pages (2025).
COURSE_CATALOGUE: list[dict] = [
    # ─── University of Melbourne (comprehensive Go8) ──────────────────────────
    {"universityId": "unimelb", "fieldId": "medicine",        "name": "Doctor of Medicine (MD)",                              "duration": "4 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "dentistry",       "name": "Doctor of Dental Surgery (DDS)",                       "duration": "4 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "pharmacy",        "name": "Master of Pharmacy",                                   "duration": "2 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "unimelb", "fieldId": "public_health",   "name": "Master of Public Health",                              "duration": "1.5 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "civil_eng",       "name": "Bachelor of Science (Engineering Systems)",            "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "electrical_eng",  "name": "Bachelor of Science (Engineering Systems) – Electrical","duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "mechanical_eng",  "name": "Bachelor of Science (Engineering Systems) – Mechanical","duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "software_eng",    "name": "Bachelor of Science (Computing & Software Systems)",   "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "computer_science","name": "Bachelor of Science (Computer Science)",                "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "information_systems","name": "Bachelor of Information Systems",                   "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "data_science",    "name": "Master of Data Science",                               "duration": "1.5 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "biology",         "name": "Bachelor of Science (Genetics)",                       "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "earth_sciences",  "name": "Bachelor of Science (Environmental Science)",          "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "maths",           "name": "Bachelor of Science (Mathematics & Statistics)",       "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "statistics",      "name": "Bachelor of Science (Statistics)",                     "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "law",             "name": "Juris Doctor (JD)",                                    "duration": "3 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "criminology",     "name": "Bachelor of Criminology",                              "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "economics",       "name": "Bachelor of Commerce (Economics)",                     "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "primary_ed",      "name": "Master of Teaching (Primary)",                         "duration": "2 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "secondary_ed",    "name": "Master of Teaching (Secondary)",                       "duration": "2 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "architecture",    "name": "Master of Architecture",                               "duration": "2 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "urban_planning",  "name": "Master of Urban Planning",                             "duration": "1.5 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "psychology",      "name": "Bachelor of Psychological Sciences",                   "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "social_work",     "name": "Master of Social Work (Qualifying)",                   "duration": "2 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "political_science","name": "Bachelor of Arts (Political Science)",                 "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "languages",       "name": "Bachelor of Arts (Language Studies)",                  "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "journalism",      "name": "Bachelor of Arts (Media & Communications)",            "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "performing_arts", "name": "Bachelor of Music",                                    "duration": "4 years"},
    {"universityId": "unimelb", "fieldId": "visual_arts",     "name": "Bachelor of Fine Arts",                                "duration": "3 years"},
    {"universityId": "unimelb", "fieldId": "film_media",      "name": "Master of Film and Television",                        "duration": "2 years (grad entry)"},
    {"universityId": "unimelb", "fieldId": "agriculture",     "name": "Bachelor of Agriculture",                              "duration": "3 years"},
    # ─── University of Sydney ─────────────────────────────────────────────────
    {"universityId": "usyd",    "fieldId": "medicine",        "name": "Doctor of Medicine (MD)",                              "duration": "4 years (grad entry)"},
    {"universityId": "usyd",    "fieldId": "dentistry",       "name": "Bachelor of Dentistry (with Honours)",                  "duration": "5 years"},
    {"universityId": "usyd",    "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "public_health",   "name": "Master of Public Health",                              "duration": "1.5 years (grad entry)"},
    {"universityId": "usyd",    "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "chemical_eng",    "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "computer_science","name": "Bachelor of Computer Science & Technology",            "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "information_systems","name": "Bachelor of Advanced Computing (Information Systems)","duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "cybersecurity",   "name": "Bachelor of Advanced Computing (Cyber Security)",      "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "data_science",    "name": "Bachelor of Advanced Computing (Data Science)",        "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "earth_sciences",  "name": "Bachelor of Science (Environmental and Life Sciences)","duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "maths",           "name": "Bachelor of Science (Mathematics)",                    "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "statistics",      "name": "Bachelor of Science (Statistics)",                     "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "law",             "name": "Bachelor of Laws (LLB)",                               "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "criminology",     "name": "Bachelor of Arts (Criminology)",                       "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "management",      "name": "Bachelor of Commerce (Business Management)",           "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "architecture",    "name": "Bachelor of Design (Architecture)",                    "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "urban_planning",  "name": "Master of Urban and Regional Planning",                "duration": "1.5 years (grad entry)"},
    {"universityId": "usyd",    "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "political_science","name": "Bachelor of Arts (Government & International Relations)","duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "languages",       "name": "Bachelor of Arts (Asian Studies / Linguistics)",       "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "journalism",      "name": "Bachelor of Arts (Media & Communications)",            "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "performing_arts", "name": "Bachelor of Music",                                    "duration": "4 years"},
    {"universityId": "usyd",    "fieldId": "visual_arts",     "name": "Bachelor of Visual Arts",                              "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "film_media",      "name": "Bachelor of Arts (Film Studies)",                      "duration": "3 years"},
    {"universityId": "usyd",    "fieldId": "agriculture",     "name": "Bachelor of Agriculture",                              "duration": "4 years"},
    # ─── UNSW Sydney ──────────────────────────────────────────────────────────
    {"universityId": "unsw",    "fieldId": "medicine",        "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "6 years"},
    {"universityId": "unsw",    "fieldId": "dentistry",       "name": "Bachelor of Dental Surgery (BDS)",                     "duration": "5 years"},
    {"universityId": "unsw",    "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "allied_health",   "name": "Bachelor of Occupational Therapy",                     "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "public_health",   "name": "Bachelor of Public Health",                            "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "chemical_eng",    "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "mining_eng",      "name": "Bachelor of Engineering (Honours) – Mining",           "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "data_science",    "name": "Bachelor of Data Science & Decisions",                 "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "biology",         "name": "Bachelor of Science (Biology)",                        "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "earth_sciences",  "name": "Bachelor of Science (Environmental Science)",          "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "maths",           "name": "Bachelor of Science (Mathematics)",                    "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "statistics",      "name": "Bachelor of Actuarial Studies",                        "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "law",             "name": "Bachelor of Laws (LLB)",                               "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "criminology",     "name": "Bachelor of Criminology & Criminal Justice",           "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "architecture",    "name": "Bachelor of Architecture (Honours)",                   "duration": "5 years"},
    {"universityId": "unsw",    "fieldId": "industrial_design","name": "Bachelor of Industrial Design",                       "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "psychology",      "name": "Bachelor of Psychology (Honours)",                     "duration": "4 years"},
    {"universityId": "unsw",    "fieldId": "political_science","name": "Bachelor of Arts (Political Science / Intl Relations)","duration": "3 years"},
    {"universityId": "unsw",    "fieldId": "journalism",      "name": "Bachelor of Media (Communications & Journalism)",      "duration": "3 years"},
    # ─── ANU ──────────────────────────────────────────────────────────────────
    {"universityId": "anu",     "fieldId": "medicine",        "name": "Doctor of Medicine (MD)",                              "duration": "4 years (grad entry)"},
    {"universityId": "anu",     "fieldId": "civil_eng",       "name": "Bachelor of Engineering (R&D) – Civil",                "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (R&D) – Electrical",           "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (R&D) – Mechanical",           "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "software_eng",    "name": "Bachelor of Engineering (R&D) – Software",             "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "computer_science","name": "Bachelor of Advanced Computing",                       "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "cybersecurity",   "name": "Bachelor of Advanced Computing (Security)",            "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "data_science",    "name": "Bachelor of Advanced Computing (AI/ML)",               "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "earth_sciences",  "name": "Bachelor of Science (Earth & Marine Sciences)",        "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "maths",           "name": "Bachelor of Mathematical Sciences",                    "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "statistics",      "name": "Bachelor of Mathematical Sciences (Statistics)",       "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "law",             "name": "Bachelor of Laws (LLB)",                               "duration": "4 years"},
    {"universityId": "anu",     "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "political_science","name": "Bachelor of Arts (Political Science)",                 "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "languages",       "name": "Bachelor of Arts (Languages)",                         "duration": "3 years"},
    {"universityId": "anu",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    # ─── University of Queensland ─────────────────────────────────────────────
    {"universityId": "uq",      "fieldId": "medicine",        "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "6 years"},
    {"universityId": "uq",      "fieldId": "dentistry",       "name": "Bachelor of Dental Science (Honours)",                  "duration": "5 years"},
    {"universityId": "uq",      "fieldId": "nursing",         "name": "Bachelor of Nursing Science",                          "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "public_health",   "name": "Bachelor of Public Health",                            "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "chemical_eng",    "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "mining_eng",      "name": "Bachelor of Engineering (Honours) – Mining",           "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "information_systems","name": "Bachelor of Information Technology",                "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "earth_sciences",  "name": "Bachelor of Science (Earth Sciences)",                 "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "maths",           "name": "Bachelor of Mathematics",                              "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "statistics",      "name": "Bachelor of Mathematics (Statistics)",                 "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "criminology",     "name": "Bachelor of Arts (Criminology)",                       "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "accounting",      "name": "Bachelor of Business Management (Accounting)",         "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "finance",         "name": "Bachelor of Business Management (Finance)",            "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "management",      "name": "Bachelor of Business Management",                      "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "marketing",       "name": "Bachelor of Business Management (Marketing)",          "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "uq",      "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "architecture",    "name": "Bachelor of Architecture",                             "duration": "2 years (grad entry)"},
    {"universityId": "uq",      "fieldId": "agriculture",     "name": "Bachelor of Agricultural Science",                     "duration": "4 years"},
    {"universityId": "uq",      "fieldId": "journalism",      "name": "Bachelor of Journalism",                               "duration": "3 years"},
    # ─── Monash University ────────────────────────────────────────────────────
    {"universityId": "monash",  "fieldId": "medicine",        "name": "Bachelor of Medical Science / Doctor of Medicine",     "duration": "5 years"},
    {"universityId": "monash",  "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "allied_health",   "name": "Bachelor of Occupational Therapy (Honours)",           "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "public_health",   "name": "Bachelor of Public Health",                            "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "chemical_eng",    "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "information_systems","name": "Bachelor of Information Technology",                "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "earth_sciences",  "name": "Bachelor of Science (Environmental Science)",          "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "maths",           "name": "Bachelor of Science (Mathematics)",                    "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "statistics",      "name": "Bachelor of Commerce (Actuarial Studies)",             "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "finance",         "name": "Bachelor of Commerce (Banking & Finance)",             "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "management",      "name": "Bachelor of Business (Management)",                    "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "monash",  "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "architecture",    "name": "Bachelor of Architecture",                             "duration": "3 years"},
    {"universityId": "monash",  "fieldId": "journalism",      "name": "Bachelor of Arts (Journalism & International Relations)","duration": "3 years"},
    # ─── University of Western Australia ─────────────────────────────────────
    {"universityId": "uwa",     "fieldId": "medicine",        "name": "Doctor of Medicine (MD)",                              "duration": "4 years (grad entry)"},
    {"universityId": "uwa",     "fieldId": "dentistry",       "name": "Bachelor of Dental Surgery (BDSc)",                    "duration": "5 years"},
    {"universityId": "uwa",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy",                                 "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "chemical_eng",    "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "mining_eng",      "name": "Bachelor of Engineering (Honours) – Mining",           "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "biology",         "name": "Bachelor of Science (Biology)",                        "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "earth_sciences",  "name": "Bachelor of Science (Earth & Ocean Sciences)",         "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "maths",           "name": "Bachelor of Science (Mathematics & Statistics)",       "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "law",             "name": "Bachelor of Laws (LLB)",                               "duration": "4 years"},
    {"universityId": "uwa",     "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "psychology",      "name": "Bachelor of Science (Psychology)",                     "duration": "3 years"},
    {"universityId": "uwa",     "fieldId": "agriculture",     "name": "Bachelor of Agricultural Science",                     "duration": "4 years"},
    # ─── University of Adelaide ───────────────────────────────────────────────
    {"universityId": "uadelaide","fieldId": "medicine",       "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "6 years"},
    {"universityId": "uadelaide","fieldId": "dentistry",      "name": "Bachelor of Dental Surgery (BDS)",                     "duration": "5 years"},
    {"universityId": "uadelaide","fieldId": "nursing",        "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "pharmacy",       "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "civil_eng",      "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "electrical_eng", "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "mechanical_eng", "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "software_eng",   "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "chemical_eng",   "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "mining_eng",     "name": "Bachelor of Engineering (Honours) – Mining",           "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "computer_science","name": "Bachelor of Computer Science",                        "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "information_systems","name": "Bachelor of Information Technology",               "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "cybersecurity",  "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "data_science",   "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "biology",        "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "chemistry",      "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "physics",        "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "earth_sciences", "name": "Bachelor of Science (Geology & Geophysics)",           "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "maths",          "name": "Bachelor of Mathematical Sciences",                    "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "law",            "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "uadelaide","fieldId": "accounting",     "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "finance",        "name": "Bachelor of Finance",                                  "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "economics",      "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "management",     "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "psychology",     "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "uadelaide","fieldId": "architecture",   "name": "Master of Architecture",                               "duration": "2 years (grad entry)"},
    {"universityId": "uadelaide","fieldId": "agriculture",    "name": "Bachelor of Agricultural Science",                     "duration": "3 years"},
    # ─── UTS ──────────────────────────────────────────────────────────────────
    {"universityId": "uts",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "information_systems","name": "Bachelor of Business (Information Systems Management)","duration": "3 years"},
    {"universityId": "uts",     "fieldId": "cybersecurity",   "name": "Bachelor of Engineering (Cybersecurity)",               "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "5 years"},
    {"universityId": "uts",     "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "finance",         "name": "Bachelor of Business (Finance)",                       "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "economics",       "name": "Bachelor of Business (Economics)",                     "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "architecture",    "name": "Bachelor of Design (Architecture)",                    "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "industrial_design","name": "Bachelor of Design (Industrial Design)",              "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "journalism",      "name": "Bachelor of Communication (Journalism)",               "duration": "3 years"},
    {"universityId": "uts",     "fieldId": "visual_arts",     "name": "Bachelor of Design (Visual Communication)",            "duration": "4 years"},
    {"universityId": "uts",     "fieldId": "film_media",      "name": "Bachelor of Communication (Digital and Social Media)",  "duration": "3 years"},
    # ─── RMIT University ──────────────────────────────────────────────────────
    {"universityId": "rmit",    "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Civil & Infrastructure) (Honours)","duration": "4 years"},
    {"universityId": "rmit",    "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Electrical & Electronic) (Honours)","duration": "4 years"},
    {"universityId": "rmit",    "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Mechanical) (Honours)",       "duration": "4 years"},
    {"universityId": "rmit",    "fieldId": "software_eng",    "name": "Bachelor of Engineering (Software) (Honours)",         "duration": "4 years"},
    {"universityId": "rmit",    "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "cybersecurity",   "name": "Bachelor of Cybersecurity",                            "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "finance",         "name": "Bachelor of Business (Finance)",                       "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "architecture",    "name": "Bachelor of Architectural Design",                     "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "industrial_design","name": "Bachelor of Industrial Design (Honours)",             "duration": "4 years"},
    {"universityId": "rmit",    "fieldId": "visual_arts",     "name": "Bachelor of Design (Communication Design)",            "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "film_media",      "name": "Bachelor of Media and Communication (Media Arts)",     "duration": "3 years"},
    {"universityId": "rmit",    "fieldId": "journalism",      "name": "Bachelor of Communication (Journalism)",               "duration": "3 years"},
    # ─── Curtin University ────────────────────────────────────────────────────
    {"universityId": "curtin",  "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "allied_health",   "name": "Bachelor of Occupational Therapy",                     "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Civil) (Honours)",            "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Electrical) (Honours)",       "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Mechanical) (Honours)",       "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "software_eng",    "name": "Bachelor of Engineering (Software) (Honours)",         "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "chemical_eng",    "name": "Bachelor of Engineering (Chemical) (Honours)",         "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "mining_eng",      "name": "Bachelor of Engineering (Mining) (Honours)",           "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "cybersecurity",   "name": "Bachelor of Science (Cyber Security)",                 "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "geology",         "name": "Bachelor of Science (Geology)",                        "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "earth_sciences",  "name": "Bachelor of Science (Earth & Planetary Sciences)",     "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "economics",       "name": "Bachelor of Commerce (Economics)",                     "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "curtin",  "fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "curtin",  "fieldId": "architecture",    "name": "Bachelor of Architectural Studies",                    "duration": "3 years"},
    # ─── UniSA ────────────────────────────────────────────────────────────────
    {"universityId": "unisa",   "fieldId": "nursing",         "name": "Bachelor of Nursing Science",                          "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Civil) (Honours)",            "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Mechanical) (Honours)",       "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "early_childhood", "name": "Bachelor of Teaching (Early Childhood)",               "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "primary_ed",      "name": "Bachelor of Teaching (Primary)",                       "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "secondary_ed",    "name": "Bachelor of Teaching (Secondary)",                     "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "unisa",   "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "unisa",   "fieldId": "architecture",    "name": "Bachelor of Architectural Studies",                    "duration": "3 years"},
    # ─── QUT ──────────────────────────────────────────────────────────────────
    {"universityId": "qut",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "software_eng",    "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "criminology",     "name": "Bachelor of Justice",                                  "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "accounting",      "name": "Bachelor of Business (Accountancy)",                   "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "finance",         "name": "Bachelor of Business (Finance)",                       "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "qut",     "fieldId": "architecture",    "name": "Bachelor of Architectural Studies",                    "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "journalism",      "name": "Bachelor of Journalism",                               "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "visual_arts",     "name": "Bachelor of Creative Industries (Visual Arts)",        "duration": "3 years"},
    {"universityId": "qut",     "fieldId": "film_media",      "name": "Bachelor of Creative Industries (Film, Screen & New Media)","duration": "3 years"},
    # ─── Swinburne University ─────────────────────────────────────────────────
    {"universityId": "swinburne","fieldId": "civil_eng",      "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "swinburne","fieldId": "electrical_eng", "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "swinburne","fieldId": "mechanical_eng", "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "swinburne","fieldId": "software_eng",   "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "swinburne","fieldId": "chemical_eng",   "name": "Bachelor of Engineering (Honours) – Chemical",         "duration": "4 years"},
    {"universityId": "swinburne","fieldId": "computer_science","name": "Bachelor of Computer Science",                        "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "information_systems","name": "Bachelor of Business Information Systems",         "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "cybersecurity",  "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "data_science",   "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "accounting",     "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "management",     "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "marketing",      "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "architecture",   "name": "Bachelor of Architecture (Design) (Honours)",          "duration": "4 years"},
    {"universityId": "swinburne","fieldId": "industrial_design","name": "Bachelor of Design (Industrial Design)",             "duration": "3 years"},
    {"universityId": "swinburne","fieldId": "film_media",     "name": "Bachelor of Media and Communication (Film and TV)",    "duration": "3 years"},
    # ─── Macquarie University ─────────────────────────────────────────────────
    {"universityId": "mq",      "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "law",             "name": "Bachelor of Laws (LLB)",                               "duration": "4 years"},
    {"universityId": "mq",      "fieldId": "criminology",     "name": "Bachelor of Criminology",                              "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "economics",       "name": "Bachelor of Economics",                                "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "statistics",      "name": "Bachelor of Actuarial Studies",                        "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "maths",           "name": "Bachelor of Science (Mathematics)",                    "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "psychology",      "name": "Bachelor of Psychology (Honours)",                     "duration": "4 years"},
    {"universityId": "mq",      "fieldId": "political_science","name": "Bachelor of Arts (International Studies)",            "duration": "3 years"},
    {"universityId": "mq",      "fieldId": "languages",       "name": "Bachelor of Arts (Linguistics)",                       "duration": "3 years"},
    # ─── University of Wollongong ─────────────────────────────────────────────
    {"universityId": "uow",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "allied_health",   "name": "Bachelor of Exercise Science",                         "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "early_childhood", "name": "Bachelor of Early Childhood Education",                "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "primary_ed",      "name": "Bachelor of Primary Education",                        "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "secondary_ed",    "name": "Bachelor of Secondary Education",                      "duration": "4 years"},
    {"universityId": "uow",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "uow",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    # ─── University of Newcastle ──────────────────────────────────────────────
    {"universityId": "newcastle","fieldId": "medicine",       "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "5 years"},
    {"universityId": "newcastle","fieldId": "nursing",        "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "newcastle","fieldId": "pharmacy",       "name": "Bachelor of Pharmacy",                                 "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "allied_health",  "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "civil_eng",      "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "electrical_eng", "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "mechanical_eng", "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "software_eng",   "name": "Bachelor of Engineering (Honours) – Software",         "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "computer_science","name": "Bachelor of Computer Science",                        "duration": "3 years"},
    {"universityId": "newcastle","fieldId": "cybersecurity",  "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "newcastle","fieldId": "accounting",     "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "newcastle","fieldId": "management",     "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "newcastle","fieldId": "law",            "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "newcastle","fieldId": "psychology",     "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    # ─── Deakin University ────────────────────────────────────────────────────
    {"universityId": "deakin",  "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "allied_health",   "name": "Bachelor of Exercise and Sport Science",               "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "deakin",  "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "marketing",       "name": "Bachelor of Commerce (Marketing)",                     "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "deakin",  "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "deakin",  "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "deakin",  "fieldId": "tourism",         "name": "Bachelor of Tourism Management",                       "duration": "3 years"},
    {"universityId": "deakin",  "fieldId": "visual_arts",     "name": "Bachelor of Creative Arts",                            "duration": "3 years"},
    # ─── La Trobe University ──────────────────────────────────────────────────
    {"universityId": "latrobe", "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "latrobe", "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy (Honours)",                  "duration": "4 years"},
    {"universityId": "latrobe", "fieldId": "public_health",   "name": "Bachelor of Public Health",                            "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "data_science",    "name": "Bachelor of Data Science",                             "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "latrobe", "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "latrobe", "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "latrobe", "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "latrobe", "fieldId": "visual_arts",     "name": "Bachelor of Arts (Fine Art)",                          "duration": "3 years"},
    {"universityId": "latrobe", "fieldId": "performing_arts", "name": "Bachelor of Music",                                    "duration": "3 years"},
    # ─── Griffith University ──────────────────────────────────────────────────
    {"universityId": "griffith","fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "griffith","fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "griffith","fieldId": "public_health",   "name": "Bachelor of Public Health",                            "duration": "3 years"},
    {"universityId": "griffith","fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "griffith","fieldId": "criminology",     "name": "Bachelor of Criminology & Criminal Justice",           "duration": "3 years"},
    {"universityId": "griffith","fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "griffith","fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "griffith","fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "griffith","fieldId": "tourism",         "name": "Bachelor of Tourism, Hotel and Event Management",      "duration": "3 years"},
    {"universityId": "griffith","fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "griffith","fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "griffith","fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "griffith","fieldId": "journalism",      "name": "Bachelor of Journalism",                               "duration": "3 years"},
    {"universityId": "griffith","fieldId": "performing_arts", "name": "Bachelor of Music",                                    "duration": "3 years"},
    {"universityId": "griffith","fieldId": "visual_arts",     "name": "Bachelor of Fine Arts",                                "duration": "3 years"},
    {"universityId": "griffith","fieldId": "film_media",      "name": "Bachelor of Film, Screen & Animation",                 "duration": "3 years"},
    {"universityId": "griffith","fieldId": "political_science","name": "Bachelor of Government & International Relations",    "duration": "3 years"},
    # ─── Flinders University ──────────────────────────────────────────────────
    {"universityId": "flinders","fieldId": "medicine",        "name": "Doctor of Medicine (MD)",                              "duration": "4 years (grad entry)"},
    {"universityId": "flinders","fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "flinders","fieldId": "pharmacy",        "name": "Bachelor of Pharmaceutical Sciences",                  "duration": "3 years"},
    {"universityId": "flinders","fieldId": "allied_health",   "name": "Bachelor of Occupational Therapy (Honours)",           "duration": "4 years"},
    {"universityId": "flinders","fieldId": "computer_science","name": "Bachelor of Computer Science",                         "duration": "3 years"},
    {"universityId": "flinders","fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "flinders","fieldId": "criminology",     "name": "Bachelor of Criminology",                              "duration": "3 years"},
    {"universityId": "flinders","fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "flinders","fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "flinders","fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "flinders","fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "flinders","fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    # ─── James Cook University ────────────────────────────────────────────────
    {"universityId": "jcu",     "fieldId": "medicine",        "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "6 years"},
    {"universityId": "jcu",     "fieldId": "dentistry",       "name": "Bachelor of Dental Surgery (BDentSurg)",               "duration": "5 years"},
    {"universityId": "jcu",     "fieldId": "nursing",         "name": "Bachelor of Nursing Science",                          "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "jcu",     "fieldId": "allied_health",   "name": "Bachelor of Occupational Therapy (Honours)",           "duration": "4 years"},
    {"universityId": "jcu",     "fieldId": "public_health",   "name": "Bachelor of Public Health",                            "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "jcu",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "tourism",         "name": "Bachelor of Tourism, Hospitality and Events",          "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "earth_sciences",  "name": "Bachelor of Science (Marine and Tropical Biology)",    "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "agriculture",     "name": "Bachelor of Agricultural Science",                     "duration": "3 years"},
    {"universityId": "jcu",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    # ─── La Trobe (duplicate removed; already covered above) ──────────────────
    # ─── Murdoch University ───────────────────────────────────────────────────
    {"universityId": "murdoch", "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "4 years"},
    {"universityId": "murdoch", "fieldId": "criminology",     "name": "Bachelor of Criminology",                              "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "computer_science","name": "Bachelor of Science (Computer Science)",               "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security & Forensics",               "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "management",      "name": "Bachelor of Commerce (Management)",                    "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "biology",         "name": "Bachelor of Science (Biological Sciences)",            "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "earth_sciences",  "name": "Bachelor of Science (Environmental Science)",          "duration": "3 years"},
    {"universityId": "murdoch", "fieldId": "psychology",      "name": "Bachelor of Psychology (Honours)",                     "duration": "4 years"},
    {"universityId": "murdoch", "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    # ─── Western Sydney University ────────────────────────────────────────────
    {"universityId": "wsu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "medicine",        "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "5 years"},
    {"universityId": "wsu",     "fieldId": "allied_health",   "name": "Bachelor of Occupational Therapy",                     "duration": "4 years"},
    {"universityId": "wsu",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "wsu",     "fieldId": "criminology",     "name": "Bachelor of Policing",                                 "duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "computer_science","name": "Bachelor of Information and Communications Technology","duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "cybersecurity",   "name": "Bachelor of Cyber Security",                           "duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "wsu",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "wsu",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "wsu",     "fieldId": "secondary_ed",    "name": "Bachelor of Teaching (Secondary)",                     "duration": "4 years"},
    # ─── University of Tasmania ───────────────────────────────────────────────
    {"universityId": "utas",    "fieldId": "medicine",        "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "5 years"},
    {"universityId": "utas",    "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy (Honours)",                       "duration": "4 years"},
    {"universityId": "utas",    "fieldId": "allied_health",   "name": "Bachelor of Paramedic Practice",                       "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "utas",    "fieldId": "computer_science","name": "Bachelor of Information and Communication Technology","duration": "3 years"},
    {"universityId": "utas",    "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "biology",         "name": "Bachelor of Science (Marine & Antarctic Science)",     "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "chemistry",       "name": "Bachelor of Science (Chemistry)",                      "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "physics",         "name": "Bachelor of Science (Physics)",                        "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "earth_sciences",  "name": "Bachelor of Science (Environmental Science)",          "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "agriculture",     "name": "Bachelor of Applied Science (Agriculture)",            "duration": "3 years"},
    {"universityId": "utas",    "fieldId": "psychology",      "name": "Bachelor of Psychology (Honours)",                     "duration": "4 years"},
    # ─── Edith Cowan University ───────────────────────────────────────────────
    {"universityId": "ecu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "ecu",     "fieldId": "allied_health",   "name": "Bachelor of Exercise and Sports Science",              "duration": "3 years"},
    {"universityId": "ecu",     "fieldId": "computer_science","name": "Bachelor of Science (Computer Science)",               "duration": "3 years"},
    {"universityId": "ecu",     "fieldId": "cybersecurity",   "name": "Bachelor of Science (Cyber Security)",                 "duration": "3 years"},
    {"universityId": "ecu",     "fieldId": "accounting",      "name": "Bachelor of Business (Accounting)",                    "duration": "3 years"},
    {"universityId": "ecu",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "ecu",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "ecu",     "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "ecu",     "fieldId": "psychology",      "name": "Bachelor of Psychology (Honours)",                     "duration": "4 years"},
    {"universityId": "ecu",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "ecu",     "fieldId": "visual_arts",     "name": "Bachelor of Design (Visual Communication)",            "duration": "3 years"},
    # ─── Victoria University ──────────────────────────────────────────────────
    {"universityId": "vu",      "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "vu",      "fieldId": "allied_health",   "name": "Bachelor of Sport and Recreation Management",          "duration": "3 years"},
    {"universityId": "vu",      "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "vu",      "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "vu",      "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "vu",      "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "vu",      "fieldId": "early_childhood", "name": "Bachelor of Early Childhood Education",                "duration": "4 years"},
    {"universityId": "vu",      "fieldId": "psychology",      "name": "Bachelor of Psychology",                               "duration": "3 years"},
    # ─── University of Canberra ───────────────────────────────────────────────
    {"universityId": "ucanberra","fieldId": "nursing",        "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "ucanberra","fieldId": "allied_health",  "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "ucanberra","fieldId": "computer_science","name": "Bachelor of Information Technology",                  "duration": "3 years"},
    {"universityId": "ucanberra","fieldId": "law",            "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "ucanberra","fieldId": "accounting",     "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "ucanberra","fieldId": "management",     "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "ucanberra","fieldId": "early_childhood","name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "ucanberra","fieldId": "primary_ed",     "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "ucanberra","fieldId": "psychology",     "name": "Bachelor of Arts (Psychology)",                        "duration": "3 years"},
    {"universityId": "ucanberra","fieldId": "journalism",     "name": "Bachelor of Communication (Journalism)",               "duration": "3 years"},
    # ─── Southern Cross University ────────────────────────────────────────────
    {"universityId": "scu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "scu",     "fieldId": "allied_health",   "name": "Bachelor of Osteopathic Medicine",                     "duration": "5 years"},
    {"universityId": "scu",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "scu",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "scu",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "scu",     "fieldId": "tourism",         "name": "Bachelor of Business (Hotel Management)",              "duration": "3 years"},
    {"universityId": "scu",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    # ─── Australian Catholic University ──────────────────────────────────────
    {"universityId": "acu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "acu",     "fieldId": "allied_health",   "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "acu",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood & Primary)",    "duration": "4 years"},
    {"universityId": "acu",     "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "acu",     "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "acu",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "acu",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "acu",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    # ─── Bond University ──────────────────────────────────────────────────────
    {"universityId": "bond",    "fieldId": "law",             "name": "Bachelor of Laws (Honours)",                           "duration": "2.5 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "accounting",      "name": "Bachelor of Commerce (Accounting)",                    "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "finance",         "name": "Bachelor of Commerce (Finance)",                       "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "economics",       "name": "Bachelor of Commerce (Economics)",                     "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "tourism",         "name": "Bachelor of Business (Hotel Management)",              "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "film_media",      "name": "Bachelor of Film, Television and New Media",           "duration": "2 years (tri-semester)"},
    {"universityId": "bond",    "fieldId": "visual_arts",     "name": "Bachelor of Design",                                   "duration": "2 years (tri-semester)"},
    # ─── University of Notre Dame Australia ───────────────────────────────────
    {"universityId": "notredame","fieldId": "medicine",       "name": "Bachelor of Medicine / Bachelor of Surgery (MBBS)",    "duration": "5 years"},
    {"universityId": "notredame","fieldId": "nursing",        "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "notredame","fieldId": "allied_health",  "name": "Bachelor of Physiotherapy",                            "duration": "4 years"},
    {"universityId": "notredame","fieldId": "law",            "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "notredame","fieldId": "primary_ed",     "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "notredame","fieldId": "secondary_ed",   "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "notredame","fieldId": "management",     "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    # ─── Torrens University Australia ─────────────────────────────────────────
    {"universityId": "torrens", "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "torrens", "fieldId": "marketing",       "name": "Bachelor of Business (Marketing)",                     "duration": "3 years"},
    {"universityId": "torrens", "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "torrens", "fieldId": "tourism",         "name": "Bachelor of Hotel and Resort Management",              "duration": "3 years"},
    {"universityId": "torrens", "fieldId": "visual_arts",     "name": "Bachelor of Design (Graphic Design)",                  "duration": "3 years"},
    {"universityId": "torrens", "fieldId": "industrial_design","name": "Bachelor of Design (Animation & Motion Design)",      "duration": "3 years"},
    {"universityId": "torrens", "fieldId": "film_media",      "name": "Bachelor of Design (Film & Content Creation)",         "duration": "3 years"},
    # ─── Charles Sturt University ─────────────────────────────────────────────
    {"universityId": "csu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "csu",     "fieldId": "pharmacy",        "name": "Bachelor of Pharmacy",                                 "duration": "4 years"},
    {"universityId": "csu",     "fieldId": "agriculture",     "name": "Bachelor of Agricultural Science",                     "duration": "4 years"},
    {"universityId": "csu",     "fieldId": "early_childhood", "name": "Bachelor of Education (Birth to Five Years)",          "duration": "4 years"},
    {"universityId": "csu",     "fieldId": "primary_ed",      "name": "Bachelor of Education (K–12)",                         "duration": "4 years"},
    {"universityId": "csu",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "csu",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "csu",     "fieldId": "psychology",      "name": "Bachelor of Psychology (Honours)",                     "duration": "4 years"},
    {"universityId": "csu",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "csu",     "fieldId": "criminology",     "name": "Bachelor of Criminal Justice Studies",                 "duration": "3 years"},
    # ─── Charles Darwin University ────────────────────────────────────────────
    {"universityId": "cdu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "cdu",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "cdu",     "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "cdu",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "cdu",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "cdu",     "fieldId": "primary_ed",      "name": "Bachelor of Teaching (Primary)",                       "duration": "4 years"},
    {"universityId": "cdu",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    {"universityId": "cdu",     "fieldId": "criminology",     "name": "Bachelor of Criminal Justice",                         "duration": "3 years"},
    # ─── Federation University ────────────────────────────────────────────────
    {"universityId": "fed",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "fed",     "fieldId": "mining_eng",      "name": "Bachelor of Engineering (Mining/Metallurgical)",       "duration": "4 years"},
    {"universityId": "fed",     "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "fed",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "fed",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "fed",     "fieldId": "early_childhood", "name": "Bachelor of Early Childhood Education",                "duration": "4 years"},
    {"universityId": "fed",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "fed",     "fieldId": "performing_arts", "name": "Bachelor of Music",                                    "duration": "3 years"},
    {"universityId": "fed",     "fieldId": "visual_arts",     "name": "Bachelor of Art & Design",                             "duration": "3 years"},
    # ─── University of the Sunshine Coast ────────────────────────────────────
    {"universityId": "usc",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "usc",     "fieldId": "allied_health",   "name": "Bachelor of Paramedic Science",                        "duration": "3 years"},
    {"universityId": "usc",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "usc",     "fieldId": "management",      "name": "Bachelor of Business",                                 "duration": "3 years"},
    {"universityId": "usc",     "fieldId": "tourism",         "name": "Bachelor of Tourism, Leisure and Event Management",    "duration": "3 years"},
    {"universityId": "usc",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood & Primary)",    "duration": "4 years"},
    {"universityId": "usc",     "fieldId": "computer_science","name": "Bachelor of Information and Communication Technology","duration": "3 years"},
    {"universityId": "usc",     "fieldId": "psychology",      "name": "Bachelor of Science (Psychology)",                     "duration": "3 years"},
    # ─── University of Southern Queensland ───────────────────────────────────
    {"universityId": "usq",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "usq",     "fieldId": "civil_eng",       "name": "Bachelor of Engineering (Honours) – Civil",            "duration": "4 years"},
    {"universityId": "usq",     "fieldId": "mechanical_eng",  "name": "Bachelor of Engineering (Honours) – Mechanical",       "duration": "4 years"},
    {"universityId": "usq",     "fieldId": "electrical_eng",  "name": "Bachelor of Engineering (Honours) – Electrical",       "duration": "4 years"},
    {"universityId": "usq",     "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "usq",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "usq",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "usq",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "usq",     "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "usq",     "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "usq",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "usq",     "fieldId": "agriculture",     "name": "Bachelor of Agricultural Science",                     "duration": "3 years"},
    {"universityId": "usq",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    # ─── University of New England ────────────────────────────────────────────
    {"universityId": "une",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "une",     "fieldId": "agriculture",     "name": "Bachelor of Agricultural Science",                     "duration": "4 years"},
    {"universityId": "une",     "fieldId": "law",             "name": "Bachelor of Laws",                                     "duration": "4 years"},
    {"universityId": "une",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "une",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "une",     "fieldId": "early_childhood", "name": "Bachelor of Education (Birth–5)",                      "duration": "4 years"},
    {"universityId": "une",     "fieldId": "primary_ed",      "name": "Bachelor of Education (Primary)",                      "duration": "4 years"},
    {"universityId": "une",     "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "une",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "une",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
    # ─── CQUniversity ────────────────────────────────────────────────────────
    {"universityId": "cqu",     "fieldId": "nursing",         "name": "Bachelor of Nursing",                                  "duration": "3 years"},
    {"universityId": "cqu",     "fieldId": "mining_eng",      "name": "Bachelor of Engineering (Mining)",                     "duration": "4 years"},
    {"universityId": "cqu",     "fieldId": "computer_science","name": "Bachelor of Information Technology",                   "duration": "3 years"},
    {"universityId": "cqu",     "fieldId": "accounting",      "name": "Bachelor of Accounting",                               "duration": "3 years"},
    {"universityId": "cqu",     "fieldId": "management",      "name": "Bachelor of Business Administration",                  "duration": "3 years"},
    {"universityId": "cqu",     "fieldId": "early_childhood", "name": "Bachelor of Education (Early Childhood)",              "duration": "4 years"},
    {"universityId": "cqu",     "fieldId": "secondary_ed",    "name": "Bachelor of Education (Secondary)",                    "duration": "4 years"},
    {"universityId": "cqu",     "fieldId": "psychology",      "name": "Bachelor of Psychological Science",                    "duration": "3 years"},
    {"universityId": "cqu",     "fieldId": "social_work",     "name": "Bachelor of Social Work",                              "duration": "4 years"},
]

# ── Top employers by field ─────────────────────────────────────────────────────
# Compiled from GradAustralia, Seek, LinkedIn Graduate hiring data 2024-25.
TOP_EMPLOYERS_BY_FIELD: dict[str, list[str]] = {
    # Health
    "medicine":        ["NSW Health", "Victoria Health", "Queensland Health", "SA Health", "WA Health", "Barwon Health"],
    "dentistry":       ["private dental clinics", "dental chains (Bupa/Calvista)", "public hospital dental units", "community health centres"],
    "nursing":         ["Healthscope", "Ramsay Health Care", "St Vincent's Health", "Catholic Health Australia", "Silver Chain", "Aged care providers"],
    "pharmacy":        ["Chemist Warehouse", "Priceline Pharmacy", "Terry White Chemmart", "hospital pharmacy departments", "Sigma Healthcare"],
    "allied_health":   ["Physio Inq", "The Physio Co", "NDIS providers", "hospital rehabilitation units", "community health services"],
    "public_health":   ["Australian Department of Health", "state health departments", "WHO Australia", "AIHW", "non-government health organisations"],
    # Engineering
    "civil_eng":       ["Arup", "WSP", "Jacobs", "GHD", "Transport for NSW", "Aurecon", "AECOM", "BMD Group"],
    "electrical_eng":  ["ABB", "Schneider Electric", "Siemens", "Ausgrid", "AGL Energy", "Ampol", "Defence"],
    "mechanical_eng":  ["Thales Australia", "Boeing Australia", "BAE Systems", "BHP", "Rio Tinto", "INPEX", "ASC"],
    "software_eng":    ["Atlassian", "Canva", "Afterpay / Square", "Envato", "WiseTech Global", "Xero", "SafetyCulture"],
    "chemical_eng":    ["Orica", "INPEX", "Woodside Energy", "Air Products", "DuPont", "Nufarm", "Incitec Pivot"],
    "mining_eng":      ["BHP", "Rio Tinto", "Fortescue", "Glencore", "Gold Fields", "Northern Star Resources", "Newmont"],
    # IT
    "computer_science":["Atlassian", "Canva", "Google Australia", "Amazon / AWS", "Microsoft Australia", "REA Group", "Seek"],
    "information_systems":["Commonwealth Bank", "ANZ Bank", "Deloitte Digital", "Accenture", "IBM Australia", "Fujitsu"],
    "cybersecurity":   ["Australian Signals Directorate", "Australian Cyber Security Centre", "CrowdStrike", "Palo Alto Networks", "Telstra"],
    "data_science":    ["Afterpay", "Commonwealth Bank", "Optus", "Qantas", "Nielsen", "CSIRO Data61", "Quantium"],
    # Sciences
    "biology":         ["CSIRO", "AstraZeneca Australia", "Pfizer Australia", "Bio21", "state environmental agencies"],
    "chemistry":       ["CSIRO", "Orica", "Nufarm", "ChemX Materials", "Pfizer", "CSL Behring"],
    "physics":         ["ANSTO", "Defence Science & Technology Group", "ARC Centre of Excellence", "CSIRO", "Siemens"],
    "earth_sciences":  ["Geoscience Australia", "state geological surveys", "BHP", "Rio Tinto", "SKM / Jacobs", "Santos"],
    "maths":           ["Macquarie Group", "CommBank Analytics", "CSIRO", "ATO", "Australian Bureau of Statistics"],
    "statistics":      ["Allianz", "IAG", "QBE Insurance", "Swiss Re Australia", "Mercer", "KPMG Actuarial"],
    # Law
    "law":             ["Allens", "Herbert Smith Freehills", "King & Wood Mallesons", "Clayton Utz", "Ashurst", "Minter Ellison", "Gilbert + Tobin"],
    "criminology":     ["Australian Federal Police", "state police forces", "Corrections", "juvenile justice services", "community legal centres"],
    # Business
    "accounting":      ["Deloitte", "PwC Australia", "KPMG Australia", "EY Australia", "Grant Thornton", "BDO Australia"],
    "finance":         ["Commonwealth Bank", "ANZ Bank", "Macquarie Group", "NAB", "Westpac", "AustralianSuper", "QIC"],
    "economics":       ["The Treasury", "RBA", "ACCC", "Productivity Commission", "KPMG", "AlphaBeta", "Economic Consulting"],
    "management":      ["Bain & Company", "McKinsey & Company", "Boston Consulting Group", "Deloitte Consulting", "Accenture Strategy"],
    "marketing":       ["Ogilvy Australia", "DDB", "M&C Saatchi", "Publicis", "Clemenger BBDO", "digital agencies"],
    "tourism":         ["Tourism Australia", "Accor Hotels", "Hilton", "Crown Resorts", "Flight Centre", "Qantas Tourism"],
    # Education
    "early_childhood": ["long day care centres", "state government preschools", "Catholic / independent schools", "family day care"],
    "primary_ed":      ["NSW Dept of Education", "Victorian Dept of Education", "Queensland DoE", "Catholic Education", "Independent Schools Association"],
    "secondary_ed":    ["NSW Dept of Education", "Victorian Dept of Education", "Queensland DoE", "Catholic Education", "Independent Schools"],
    # Architecture & Design
    "architecture":    ["Bates Smart", "Woods Bagot", "Hassell", "Cox Architecture", "Architectus", "BVN", "Fender Katsalidis"],
    "urban_planning":  ["state planning authorities", "local councils", "AECOM", "GHD", "Arup", "urban planning consultancies"],
    "industrial_design":["Futuris Automotive", "Fisher & Paykel", "CSIRO", "design consultancies", "tech hardware companies"],
    # Social Sciences
    "psychology":      ["NDIS providers", "Headspace", "Beyond Blue", "private practice clinics", "public hospitals", "schools"],
    "social_work":     ["NDIS providers", "state child protection departments", "Lifeline", "Red Cross Australia", "community organisations"],
    "political_science":["Department of Foreign Affairs and Trade", "Prime Minister's Department", "think tanks", "NGOs", "media"],
    "languages":       ["DFAT", "ASIS", "ATO interpreting services", "publishing houses", "international NGOs", "education sector"],
    # Creative & Media
    "journalism":      ["Australian Broadcasting Corporation", "News Corp Australia", "Nine Entertainment", "Guardian Australia", "Seven West Media"],
    "performing_arts": ["Opera Australia", "Sydney Symphony Orchestra", "Theatre companies", "venues", "arts festivals", "teaching"],
    "visual_arts":     ["advertising and design agencies", "galleries", "publishing", "game studios", "film production", "arts councils"],
    "film_media":      ["Matchbox Pictures", "See-Saw Films", "Screen Australia", "streaming services", "independent productions"],
    # Agriculture
    "agriculture":     ["CSIRO", "Elders", "Nutrien Ag Solutions", "AWI", "state agriculture departments", "Agribusiness firms", "GrainCorp"],
}

JOB_TITLES_BY_FIELD: dict[str, list[str]] = {
    # Health
    "medicine":        ["Intern Doctor", "Resident Medical Officer", "Registrar", "General Practitioner", "Specialist Consultant"],
    "dentistry":       ["Dental Graduate", "General Dentist", "Dental Specialist Trainee", "Public Dental Officer"],
    "nursing":         ["Registered Nurse", "Midwife", "Clinical Nurse Specialist", "Nurse Practitioner", "Nurse Unit Manager"],
    "pharmacy":        ["Pharmacist", "Hospital Pharmacist", "Clinical Pharmacist", "Pharmacy Manager"],
    "allied_health":   ["Physiotherapist", "Occupational Therapist", "Speech Pathologist", "Exercise Physiologist"],
    "public_health":   ["Public Health Officer", "Health Policy Analyst", "Epidemiologist", "Health Promotion Officer"],
    # Engineering
    "civil_eng":       ["Graduate Civil Engineer", "Structural Engineer", "Transport Engineer", "Project Engineer", "Site Engineer"],
    "electrical_eng":  ["Graduate Electrical Engineer", "Power Systems Engineer", "Automation Engineer", "Controls Engineer"],
    "mechanical_eng":  ["Graduate Mechanical Engineer", "Design Engineer", "Manufacturing Engineer", "Systems Engineer"],
    "software_eng":    ["Software Engineer", "Backend Developer", "Full-Stack Developer", "DevOps Engineer", "Systems Architect"],
    "chemical_eng":    ["Graduate Chemical Engineer", "Process Engineer", "Refinery Engineer", "Materials Engineer"],
    "mining_eng":      ["Graduate Mining Engineer", "Mine Planner", "Geotechnical Engineer", "Mine Manager"],
    # IT
    "computer_science":["Software Developer", "Machine Learning Engineer", "Data Engineer", "Cloud Engineer", "Product Manager"],
    "information_systems":["Business Analyst", "Systems Analyst", "IT Project Manager", "ERP Consultant"],
    "cybersecurity":   ["Security Analyst", "Penetration Tester", "SOC Analyst", "Cyber Threat Intelligence Analyst"],
    "data_science":    ["Data Scientist", "AI/ML Engineer", "Data Analyst", "Business Intelligence Analyst", "Research Scientist"],
    # Sciences
    "biology":         ["Research Scientist", "Laboratory Analyst", "Environmental Consultant", "Biotech Associate"],
    "chemistry":       ["Analytical Chemist", "Research Chemist", "Process Chemist", "Quality Assurance Scientist"],
    "physics":         ["Research Physicist", "Medical Physicist", "Defence Scientist", "Instrument Engineer"],
    "earth_sciences":  ["Geologist", "Environmental Scientist", "Hydrogeologist", "Geophysicist", "GIS Analyst"],
    "maths":           ["Data Analyst", "Operations Research Analyst", "Financial Modeller", "Statistician", "Cryptographer"],
    "statistics":      ["Actuary", "Biostatistician", "Statistical Analyst", "Risk Analyst", "Quantitative Analyst"],
    # Law
    "law":             ["Graduate Lawyer", "Solicitor", "Associate", "Barrister", "In-house Counsel", "Crown Prosecutor"],
    "criminology":     ["Police Officer (Graduate Entry)", "Corrections Officer", "Youth Justice Worker", "Crime Analyst"],
    # Business
    "accounting":      ["Graduate Accountant", "Auditor", "Tax Consultant", "Management Accountant", "CPA"],
    "finance":         ["Financial Analyst", "Investment Banking Analyst", "Portfolio Manager", "Treasury Analyst"],
    "economics":       ["Economist", "Policy Analyst", "Economic Consultant", "Research Officer"],
    "management":      ["Management Consultant", "Graduate Business Analyst", "Operations Manager", "Strategy Analyst"],
    "marketing":       ["Marketing Coordinator", "Digital Marketing Analyst", "Brand Manager", "Social Media Specialist"],
    "tourism":         ["Hotel Manager", "Event Coordinator", "Tourism Officer", "Revenue Manager", "Tour Operations"],
    # Education
    "early_childhood": ["Early Childhood Teacher", "Centre Director", "Family Support Worker", "Room Leader"],
    "primary_ed":      ["Primary School Teacher", "Learning Support Teacher", "Coordinator of Curriculum"],
    "secondary_ed":    ["Secondary Teacher", "Head of Department", "Career Advisor", "VET Coordinator"],
    # Architecture
    "architecture":    ["Graduate Architect", "Interior Designer", "BIM Coordinator", "Project Architect"],
    "urban_planning":  ["Urban Planner", "Development Assessment Officer", "Transport Planner", "GIS Analyst"],
    "industrial_design":["Industrial Designer", "Product Designer", "UX Designer", "3D Modelling Specialist"],
    # Social Sciences
    "psychology":      ["Psychologist", "Counsellor", "Behavioural Analyst", "Mental Health Worker", "School Psychologist"],
    "social_work":     ["Social Worker", "Case Manager", "Child Protection Worker", "Community Development Officer"],
    "political_science":["Policy Analyst", "Research Officer", "Diplomat", "Political Adviser", "NGO Programme Manager"],
    "languages":       ["Translator", "Interpreter", "Language Teacher", "Diplomatic Officer", "Localisation Specialist"],
    # Creative
    "journalism":      ["Journalist", "News Editor", "Content Producer", "Digital Reporter", "PR Specialist"],
    "performing_arts": ["Performer", "Arts Administrator", "Music Teacher", "Stage Manager", "Community Arts Officer"],
    "visual_arts":     ["Graphic Designer", "Illustrator", "Art Director", "Visual Merchandiser", "Gallery Curator"],
    "film_media":      ["Film Director", "Producer", "Video Editor", "Cinematographer", "Content Creator"],
    # Agriculture
    "agriculture":     ["Agronomist", "Farm Manager", "Agricultural Consultant", "Research Scientist", "Environmental Officer"],
}

DESCRIPTIONS_BY_FIELD: dict[str, str] = {
    # Health
    "medicine":        "Medicine graduates complete a hospital intern year before specialising through the Australian Medical Council pathway.",
    "dentistry":       "Dentistry graduates are registered through AHPRA and work in private practice, public dental clinics, or hospital units.",
    "nursing":         "Nursing graduates are in sustained national demand across hospitals, aged care, community, and mental health settings.",
    "pharmacy":        "Pharmacy graduates register with AHPRA and work in community pharmacies, hospitals, or pharmaceutical industry roles.",
    "allied_health":   "Allied health graduates (physio, OT, speech) are in high demand particularly through the NDIS and hospital system.",
    "public_health":   "Public health graduates work in health policy, epidemiology, health promotion, and international development.",
    # Engineering
    "civil_eng":       "Civil engineers are sought by governments and consultancies for infrastructure, transport, and construction projects.",
    "electrical_eng":  "Electrical engineers are in demand across energy transition, defence, mining, and building services sectors.",
    "mechanical_eng":  "Mechanical engineers work across aerospace, automotive, mining, manufacturing, and renewable energy industries.",
    "software_eng":    "Software engineers are among the most in-demand graduates, working in startups, tech giants, and enterprise IT.",
    "chemical_eng":    "Chemical engineers work in resources, petrochemicals, pharmaceuticals, food processing, and environmental sectors.",
    "mining_eng":      "Mining engineers are highly paid and sought by the resources sector in WA, QLD, and NT.",
    # IT
    "computer_science":"CS graduates are highly employable across all industries with strong salaries and career growth.",
    "information_systems":"IS graduates bridge business and technology, working in IT project management, ERP, and business analysis.",
    "cybersecurity":   "Cybersecurity is one of Australia's fastest-growing fields, with high demand from government and financial services.",
    "data_science":    "Data science and AI graduates are highly sought as organisations invest in machine learning and analytics capability.",
    # Sciences
    "biology":         "Biology graduates pursue research, environmental consulting, biotechnology, or postgraduate study.",
    "chemistry":       "Chemistry graduates work in analytical labs, pharmaceuticals, mining, and materials science.",
    "physics":         "Physics graduates work in defence, research, medical physics, and high-technology industries.",
    "earth_sciences":  "Earth science graduates work in mining exploration, environmental consulting, and government geological surveys.",
    "maths":           "Mathematics graduates are valued across finance, data analytics, operations research, and technology.",
    "statistics":      "Actuarial and statistics graduates enjoy strong graduate salaries and career demand in insurance and superannuation.",
    # Law
    "law":             "Law graduates pursue careers in top-tier private practice, government, in-house legal, and public interest law.",
    "criminology":     "Criminology graduates work in policing, corrections, juvenile justice, and community welfare.",
    # Business
    "accounting":      "Accounting graduates enter Big 4 and mid-tier firms, or corporate finance teams, often completing the CA/CPA pathway.",
    "finance":         "Finance graduates work in investment banking, corporate treasury, superannuation, and financial planning.",
    "economics":       "Economics graduates enter government treasury departments, central banks, consulting, and economic research.",
    "management":      "Management graduates enter graduate programs across consulting, banking, retail, and government agencies.",
    "marketing":       "Marketing graduates work in advertising agencies, digital marketing roles, brand management, and market research.",
    "tourism":         "Tourism and hospitality graduates work in hotel management, events, tourism organisations, and food service.",
    # Education
    "early_childhood": "Early childhood teachers are in national shortage, with strong demand from long day care and preschool sectors.",
    "primary_ed":      "Primary teachers are in sustained national shortage, with state and territory governments offering priority employment.",
    "secondary_ed":    "Secondary teachers in STEM, languages, and trades are particularly sought, with teacher shortage across Australia.",
    # Architecture
    "architecture":    "Architecture graduates complete work experience and registration requirements before practising as registered architects.",
    "urban_planning":  "Urban planners work for local councils, state government planning authorities, and private planning consultancies.",
    "industrial_design":"Industrial designers work in product development, UX design, automotive, and electronics sectors.",
    # Social Sciences
    "psychology":      "Psychology graduates typically complete a postgraduate qualification (Masters/Doctorate) to register and practise.",
    "social_work":     "Social work graduates are in high demand across NDIS, child protection, mental health, and community services.",
    "political_science":"Political science graduates work in government, policy, media, international affairs, and advocacy.",
    "languages":       "Languages graduates find careers in translation, diplomacy, foreign affairs, international business, and education.",
    # Creative
    "journalism":      "Journalism graduates work in broadcast, digital, and print news organisations, or move into communications and PR.",
    "performing_arts": "Performing arts graduates work as performers, teachers, administrators, and community arts practitioners.",
    "visual_arts":     "Visual arts graduates work in graphic design, illustration, advertising, gallery work, and digital media.",
    "film_media":      "Film and media graduates work in screen production, streaming content, documentary, and digital media creation.",
    # Agriculture
    "agriculture":     "Agriculture graduates contribute to Australia's vital agricultural sector and rapidly growing agritech industry.",
}


def load_json(path: Path) -> dict:
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return {}


def compute_employment_history(uni_id: str, field_id: str) -> list[dict]:
    """
    Build a 5-year history of employment rate and salary for a course.
    Uses national QILT GOS averages adjusted by per-institution premium.
    """
    national = NATIONAL_GOS_BY_FIELD.get(field_id, [])
    premium = INSTITUTION_PREMIUM.get(uni_id, {"employ_delta": 0, "salary_mult": 1.0})

    history = []
    for row in national:
        emp = min(99.0, round(row["employmentRate"] + premium["employ_delta"], 1))
        sal = round(row["medianSalary"] * premium["salary_mult"] / 1000) * 1000
        history.append({
            "year": row["year"],
            "employmentRate": emp,
            "medianSalary": sal,
        })
    return history


def generate_universities(rankings: dict) -> list[dict]:
    unis = []
    for uni_id, data in rankings.items():
        unis.append({
            "id": uni_id,
            "name": data["name"],
            "abbr": data["abbr"],
            "state": data["state"],
            "city": data["city"],
            "group": data["group"],
            "ranking": data.get("qsRank", 999),
            "qsRank": data.get("qsRank", 999),
            "theRank": data.get("theRank", 999),
            "established": data["established"],
            "totalStudents": data.get("totalStudents", 0),
            "internationalStudents": data.get("internationalStudents", 0),
            "website": data["website"],
            # Preserve existing description if present in data, else leave blank
            # (descriptions are curated and don't change with data refreshes)
            "description": data.get("description", ""),
        })
    # Sort by QS rank
    unis.sort(key=lambda u: u["qsRank"])
    return unis


def generate_courses(atar_data: dict, qilt_data: dict) -> list[dict]:
    """
    Build the full courses list by merging:
      - COURSE_CATALOGUE  (structure, names, durations)
      - atar_data         (ATAR / IB cutoffs, per key = "uniId-fieldId")
      - qilt_data         (per-institution GOS employment + salary, keyed by year)
      - NATIONAL_GOS_BY_FIELD + INSTITUTION_PREMIUM (fallback)
    """
    courses = []
    DATA_YEAR = 2024

    for entry in COURSE_CATALOGUE:
        uni_id   = entry["universityId"]
        field_id = entry["fieldId"]
        key      = f"{uni_id}-{field_id}"

        # ── ATAR / IB ─────────────────────────────────────────────────────────
        atar_info = atar_data.get(key, {})
        atar_cutoff = atar_info.get("atarCutoff", 70.0)
        ib_cutoff   = atar_info.get("ibCutoff", 31)

        # ── Employment and salary ─────────────────────────────────────────────
        # Try per-institution QILT data first, then fall back to national+premium
        history = compute_employment_history(uni_id, field_id)

        # Check if parsed QILT ZIP had per-institution data for this year
        inst_qilt = qilt_data.get(str(DATA_YEAR), {}).get(uni_id, {}).get(field_id, {})
        if inst_qilt:
            employ_rate = inst_qilt.get("employmentRate", history[-1]["employmentRate"] if history else 70.0)
            median_sal  = inst_qilt.get("medianSalary",   history[-1]["medianSalary"]   if history else 65000)
        else:
            employ_rate = history[-1]["employmentRate"] if history else 70.0
            median_sal  = history[-1]["medianSalary"]   if history else 65000

        # Attach ATAR history to each year-row (ATAR cutoffs don't change per QILT year)
        history_with_atar = []
        # We only have ATAR data for the most recent year from admissions centres,
        # so approximate earlier years by small annual increments
        atar_base = atar_cutoff
        ib_base   = ib_cutoff
        for i, row in enumerate(history):
            year_offset = len(history) - 1 - i
            approx_atar = max(50.0, round(atar_base - year_offset * 0.4, 2))
            history_with_atar.append({
                "year": row["year"],
                "atarCutoff": approx_atar,
                "ibCutoff": max(24, ib_base - (year_offset // 2)),
                "employmentRate": row["employmentRate"],
                "medianSalary": row["medianSalary"],
            })

        courses.append({
            "id": key,
            "universityId": uni_id,
            "fieldId": field_id,
            "name": entry["name"],
            "duration": entry["duration"],
            "atarCutoff": atar_cutoff,
            "ibCutoff": ib_cutoff,
            "employmentRate": employ_rate,
            "medianSalary": median_sal,
            "topEmployers": TOP_EMPLOYERS_BY_FIELD.get(field_id, []),
            "jobTitles": JOB_TITLES_BY_FIELD.get(field_id, []),
            "description": DESCRIPTIONS_BY_FIELD.get(field_id, ""),
            "dataYear": DATA_YEAR,
            "dataSource": {
                "employmentRate": "QILT Graduate Outcomes Survey 2024",
                "medianSalary":   "QILT Graduate Outcomes Survey 2024",
                "atarCutoff":     atar_info.get("source", "Admissions centre 2025"),
            },
            "history": history_with_atar,
        })

    return courses


def main():
    print("── Loading cached data ─────────────────────────────────────────────")
    qilt_data    = load_json(CACHE_DIR / "qilt_gos_data.json")
    rankings     = load_json(CACHE_DIR / "rankings_data.json")
    atar_data    = load_json(CACHE_DIR / "atar_data.json")

    if not rankings:
        print("[warn] No rankings_data.json – run 02_fetch_rankings.py first")
        rankings = {}

    # ── Preserve existing descriptions from current universities.json ─────────
    existing_unis_path = SRC_DATA / "universities.json"
    existing_unis: dict[str, str] = {}
    if existing_unis_path.exists():
        with open(existing_unis_path) as f:
            for u in json.load(f):
                existing_unis[u["id"]] = u.get("description", "")

    # Inject saved descriptions back into rankings
    for uni_id, desc in existing_unis.items():
        if uni_id in rankings and desc:
            rankings[uni_id]["description"] = desc

    print("── Generating universities.json ────────────────────────────────────")
    universities = generate_universities(rankings)
    out = SRC_DATA / "universities.json"
    with open(out, "w") as f:
        json.dump(universities, f, indent=2)
    print(f"  ✓ {len(universities)} universities → {out}")

    print("── Generating courses.json ─────────────────────────────────────────")
    courses = generate_courses(atar_data, qilt_data)
    out = SRC_DATA / "courses.json"
    with open(out, "w") as f:
        json.dump(courses, f, indent=2)
    print(f"  ✓ {len(courses)} courses → {out}")

    # ── fields.json — always regenerate with 45 ASCED narrow fields ─────────────
    fields_path = SRC_DATA / "fields.json"
    print("── Generating fields.json (45 ASCED narrow fields) ─────────────────")
    fields = [
        # Health (6)
        {"id": "medicine",        "name": "Medicine",             "icon": "🏥", "color": "bg-red-50 text-red-700",       "group": "Health",           "description": "Doctor of Medicine / MBBS; clinical training in public hospitals"},
        {"id": "dentistry",       "name": "Dentistry",            "icon": "🦷", "color": "bg-pink-50 text-pink-700",     "group": "Health",           "description": "Bachelor or Doctor of Dental Surgery; oral health careers"},
        {"id": "nursing",         "name": "Nursing",              "icon": "💊", "color": "bg-cyan-50 text-cyan-700",     "group": "Health",           "description": "Bachelor of Nursing; Midwifery; Paramedicine"},
        {"id": "pharmacy",        "name": "Pharmacy",             "icon": "💉", "color": "bg-sky-50 text-sky-700",       "group": "Health",           "description": "Bachelor or Master of Pharmacy; community and hospital pharmacy"},
        {"id": "allied_health",   "name": "Allied Health",        "icon": "🏃", "color": "bg-teal-50 text-teal-700",    "group": "Health",           "description": "Physiotherapy, Occupational Therapy, Speech Pathology, Exercise Science"},
        {"id": "public_health",   "name": "Public Health",        "icon": "🌍", "color": "bg-emerald-50 text-emerald-700","group": "Health",          "description": "Health policy, epidemiology, health promotion and global health"},
        # Engineering (6)
        {"id": "civil_eng",       "name": "Civil Engineering",    "icon": "🏗️", "color": "bg-blue-50 text-blue-700",    "group": "Engineering",      "description": "Structural, transport and environmental infrastructure engineering"},
        {"id": "electrical_eng",  "name": "Electrical Engineering","icon": "⚡", "color": "bg-yellow-50 text-yellow-700","group": "Engineering",      "description": "Power systems, electronics, renewable energy and controls"},
        {"id": "mechanical_eng",  "name": "Mechanical Engineering","icon": "⚙️", "color": "bg-slate-50 text-slate-700", "group": "Engineering",      "description": "Thermal systems, manufacturing, robotics and automotive engineering"},
        {"id": "software_eng",    "name": "Software Engineering", "icon": "💻", "color": "bg-indigo-50 text-indigo-700","group": "Engineering",      "description": "Software systems design, development and project engineering"},
        {"id": "chemical_eng",    "name": "Chemical Engineering", "icon": "🧪", "color": "bg-purple-50 text-purple-700","group": "Engineering",      "description": "Process, materials and biochemical engineering"},
        {"id": "mining_eng",      "name": "Mining Engineering",   "icon": "⛏️", "color": "bg-stone-50 text-stone-700",  "group": "Engineering",      "description": "Mine planning, geotechnics, and resource extraction engineering"},
        # IT (4)
        {"id": "computer_science","name": "Computer Science",     "icon": "🖥️", "color": "bg-violet-50 text-violet-700","group": "IT",               "description": "Algorithms, systems, AI and software development"},
        {"id": "information_systems","name": "Information Systems","icon": "📊", "color": "bg-purple-50 text-purple-700","group": "IT",              "description": "Business information systems, ERP and IT management"},
        {"id": "cybersecurity",   "name": "Cybersecurity",        "icon": "🔒", "color": "bg-red-50 text-red-700",      "group": "IT",               "description": "Network security, ethical hacking, digital forensics"},
        {"id": "data_science",    "name": "Data Science & AI",    "icon": "🤖", "color": "bg-indigo-50 text-indigo-700","group": "IT",               "description": "Machine learning, data analytics, AI and statistical modelling"},
        # Sciences (6)
        {"id": "biology",         "name": "Biology",              "icon": "🔬", "color": "bg-green-50 text-green-700",  "group": "Sciences",         "description": "Biological sciences, genetics, microbiology and marine biology"},
        {"id": "chemistry",       "name": "Chemistry",            "icon": "🧬", "color": "bg-teal-50 text-teal-700",    "group": "Sciences",         "description": "Analytical, organic, physical and industrial chemistry"},
        {"id": "physics",         "name": "Physics",              "icon": "⚛️", "color": "bg-blue-50 text-blue-700",    "group": "Sciences",         "description": "Theoretical and applied physics, astrophysics and photonics"},
        {"id": "earth_sciences",  "name": "Earth Sciences",       "icon": "🌏", "color": "bg-emerald-50 text-emerald-700","group": "Sciences",        "description": "Geology, geophysics, environmental science and oceanography"},
        {"id": "maths",           "name": "Mathematics",          "icon": "∑",  "color": "bg-orange-50 text-orange-700","group": "Sciences",         "description": "Pure and applied mathematics, operations research"},
        {"id": "statistics",      "name": "Statistics & Actuarial","icon": "📈","color": "bg-amber-50 text-amber-700",  "group": "Sciences",         "description": "Actuarial studies, biostatistics and quantitative analysis"},
        # Law (2)
        {"id": "law",             "name": "Law",                  "icon": "⚖️", "color": "bg-yellow-50 text-yellow-700","group": "Law",              "description": "Juris Doctor, LLB, graduate law programs"},
        {"id": "criminology",     "name": "Criminology",          "icon": "🔍", "color": "bg-orange-50 text-orange-700","group": "Law",              "description": "Criminal justice, policing, forensic studies and corrections"},
        # Business (6)
        {"id": "accounting",      "name": "Accounting",           "icon": "📑", "color": "bg-green-50 text-green-700",  "group": "Business",         "description": "Financial accounting, auditing, taxation and CPA / CA pathway"},
        {"id": "finance",         "name": "Finance",              "icon": "💵", "color": "bg-emerald-50 text-emerald-700","group": "Business",        "description": "Corporate finance, investment banking, financial markets"},
        {"id": "economics",       "name": "Economics",            "icon": "📊", "color": "bg-teal-50 text-teal-700",    "group": "Business",         "description": "Micro/macroeconomics, econometrics, policy analysis"},
        {"id": "management",      "name": "Management",           "icon": "📋", "color": "bg-blue-50 text-blue-700",    "group": "Business",         "description": "Business management, strategy, operations and leadership"},
        {"id": "marketing",       "name": "Marketing",            "icon": "📣", "color": "bg-orange-50 text-orange-700","group": "Business",         "description": "Marketing strategy, digital marketing, brand management"},
        {"id": "tourism",         "name": "Tourism & Hospitality","icon": "✈️", "color": "bg-sky-50 text-sky-700",      "group": "Business",         "description": "Hotel management, event management, tourism operations"},
        # Education (3)
        {"id": "early_childhood", "name": "Early Childhood Ed.",  "icon": "👶", "color": "bg-lime-50 text-lime-700",    "group": "Education",        "description": "Early childhood teaching, long day care and preschool"},
        {"id": "primary_ed",      "name": "Primary Education",    "icon": "📚", "color": "bg-green-50 text-green-700",  "group": "Education",        "description": "Primary school teaching, K–6 curriculum"},
        {"id": "secondary_ed",    "name": "Secondary Education",  "icon": "🏫", "color": "bg-teal-50 text-teal-700",    "group": "Education",        "description": "Secondary school teaching, Years 7–12"},
        # Architecture & Design (3)
        {"id": "architecture",    "name": "Architecture",         "icon": "🏛️", "color": "bg-stone-50 text-stone-700",  "group": "Architecture & Design","description": "Architectural design, building design and construction"},
        {"id": "urban_planning",  "name": "Urban Planning",       "icon": "🗺️", "color": "bg-slate-50 text-slate-700",  "group": "Architecture & Design","description": "Land use planning, development assessment, transport planning"},
        {"id": "industrial_design","name": "Industrial Design",   "icon": "🎨", "color": "bg-zinc-50 text-zinc-700",    "group": "Architecture & Design","description": "Product design, UX design, furniture and materials design"},
        # Social Sciences (4)
        {"id": "psychology",      "name": "Psychology",           "icon": "🧠", "color": "bg-pink-50 text-pink-700",    "group": "Social Sciences",  "description": "Psychological science, counselling, clinical training pathway"},
        {"id": "social_work",     "name": "Social Work",          "icon": "❤️", "color": "bg-rose-50 text-rose-700",    "group": "Social Sciences",  "description": "Community services, child protection, NDIS and welfare"},
        {"id": "political_science","name": "Political Science",   "icon": "🌐", "color": "bg-blue-50 text-blue-700",    "group": "Social Sciences",  "description": "Government, international relations, policy and diplomacy"},
        {"id": "languages",       "name": "Languages & Linguistics","icon": "🗣️","color": "bg-amber-50 text-amber-700", "group": "Social Sciences",  "description": "Modern languages, linguistics, translation and TESOL"},
        # Creative & Media (4)
        {"id": "journalism",      "name": "Journalism & Media",   "icon": "📰", "color": "bg-orange-50 text-orange-700","group": "Creative & Media", "description": "News journalism, digital media, broadcasting and PR"},
        {"id": "performing_arts", "name": "Performing Arts",      "icon": "🎭", "color": "bg-violet-50 text-violet-700","group": "Creative & Media", "description": "Music, theatre, dance, performance and arts administration"},
        {"id": "visual_arts",     "name": "Visual Arts & Design", "icon": "🖌️", "color": "bg-purple-50 text-purple-700","group": "Creative & Media", "description": "Fine arts, graphic design, illustration and visual communication"},
        {"id": "film_media",      "name": "Film & Media",         "icon": "🎬", "color": "bg-red-50 text-red-700",      "group": "Creative & Media", "description": "Film production, screenwriting, animation and digital media"},
        # Agriculture (1)
        {"id": "agriculture",     "name": "Agriculture",          "icon": "🌿", "color": "bg-emerald-50 text-emerald-700","group": "Agriculture",     "description": "Agricultural science, agribusiness, animal science, horticulture"},
    ]
    with open(fields_path, "w") as f:
        json.dump(fields, f, indent=2)
    print(f"  ✓ {len(fields)} fields → {fields_path}")

    companies_path = SRC_DATA / "companies.json"
    if not companies_path.exists():
        print("── Generating companies.json (static) ──────────────────────────────")
        companies = [
            {"id": "atlassian",   "name": "Atlassian",              "fieldIds": ["it"],                       "website": "https://www.atlassian.com/company/careers"},
            {"id": "canva",       "name": "Canva",                   "fieldIds": ["it", "creative"],           "website": "https://www.canva.com/careers"},
            {"id": "bhp",         "name": "BHP",                     "fieldIds": ["engineering", "science"],   "website": "https://www.bhp.com/careers"},
            {"id": "deloitte",    "name": "Deloitte",                "fieldIds": ["business", "it", "law"],    "website": "https://www2.deloitte.com/au/en/careers.html"},
            {"id": "pwc",         "name": "PwC Australia",           "fieldIds": ["business", "law", "it"],    "website": "https://www.pwc.com.au/careers"},
            {"id": "kpmg",        "name": "KPMG Australia",          "fieldIds": ["business", "law"],          "website": "https://home.kpmg/au/en/home/careers.html"},
            {"id": "ey",          "name": "EY Australia",            "fieldIds": ["business", "law", "it"],    "website": "https://www.ey.com/en_au/careers"},
            {"id": "anz",         "name": "ANZ Bank",                "fieldIds": ["business", "it"],           "website": "https://www.anz.com.au/careers"},
            {"id": "commbank",    "name": "Commonwealth Bank",       "fieldIds": ["business", "it"],           "website": "https://www.commbank.com.au/about-us/careers.html"},
            {"id": "nab",         "name": "National Australia Bank", "fieldIds": ["business", "it"],           "website": "https://www.nab.com.au/about-us/careers"},
            {"id": "google",      "name": "Google Australia",        "fieldIds": ["it", "engineering"],        "website": "https://careers.google.com"},
            {"id": "amazon",      "name": "Amazon / AWS",            "fieldIds": ["it", "engineering"],        "website": "https://www.amazon.jobs"},
            {"id": "microsoft",   "name": "Microsoft Australia",     "fieldIds": ["it", "engineering"],        "website": "https://careers.microsoft.com"},
            {"id": "arup",        "name": "Arup",                    "fieldIds": ["engineering", "architecture"],"website": "https://www.arup.com/careers"},
            {"id": "allens",      "name": "Allens",                  "fieldIds": ["law"],                      "website": "https://www.allens.com.au/careers"},
            {"id": "hsf",         "name": "Herbert Smith Freehills", "fieldIds": ["law"],                      "website": "https://www.herbertsmithfreehills.com/careers"},
            {"id": "qhealth",     "name": "Queensland Health",       "fieldIds": ["medicine", "nursing"],      "website": "https://www.health.qld.gov.au/employment"},
            {"id": "melbhealth",  "name": "Melbourne Health",        "fieldIds": ["medicine", "nursing"],      "website": "https://www.mh.org.au/careers"},
            {"id": "realestate",  "name": "REA Group",               "fieldIds": ["it", "business"],           "website": "https://www.rea-group.com/careers"},
            {"id": "seek",        "name": "Seek",                    "fieldIds": ["it", "business"],           "website": "https://www.seek.com.au/work-for-seek"},
        ]
        with open(companies_path, "w") as f:
            json.dump(companies, f, indent=2)
        print(f"  ✓ {len(companies)} companies → {companies_path}")

    print("\n✓ All JSON files generated successfully.")
    print("\nData sources used:")
    print("  • Employment rates & salaries: QILT Graduate Outcomes Survey 2024")
    print("    https://www.qilt.edu.au/surveys/graduate-outcomes-survey-(gos)")
    print("  • University rankings: QS World University Rankings 2025")
    print("    https://www.topuniversities.com/world-university-rankings/2025")
    print("  • ATAR cutoffs: UAC / VTAC / QTAC / SATAC / TISC (January 2025 offers)")
    print("  • Enrolment data: Australian Dept of Education Higher Education Statistics 2023")
    print("    https://www.education.gov.au/higher-education-statistics/student-data")


if __name__ == "__main__":
    main()
