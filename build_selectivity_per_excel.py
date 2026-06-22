"""
build_selectivity_per_excel.py

Reads all 68 Excel files (cardio_1..34, noncardio_1..34) from:
    C:\\Users\\sushm\\OneDrive\\Desktop\\cpi_project\\data\\mine

Headers in every file (row 1):
    Column A → "compound name"
    Column B → "area percent"
    Data starts from row 2 onwards.

For EACH file, produces one JSON inside:
    C:\\Users\\sushm\\OneDrive\\Desktop\\cpi_project\\selectivity_main\\

Selectivity Score = (avg_area%_cardio / 34) - (avg_area%_noncardio / 34)
  Range: -1.0 to +1.0

Each JSON entry stores:
  {
    "compound_name"        : str,
    "area_percent"         : float,
    "selectivity_score"    : float,
    "cardio_plant_count"   : int,
    "noncardio_plant_count": int
  }

Grand summary also saved: selectivity_main/SUMMARY_ALL.json
"""

import os, re, json
import pandas as pd

# ── Paths ─────────────────────────────────────────────────────────────────────
MINE_DIR = r"C:\Users\sushm\OneDrive\Desktop\cpi_project\data\mine"
OUT_DIR  = r"C:\Users\sushm\OneDrive\Desktop\cpi_project\selectivity_main"

N_CARDIO    = 34
N_NONCARDIO = 34

# ── Helpers ───────────────────────────────────────────────────────────────────
GREEK = {'.alpha.': 'α', '.beta.': 'β', '.gamma.': 'γ', '.delta.': 'δ'}

def normalize(name: str) -> str:
    nl = str(name).strip().lower()
    for d, g in GREEK.items():
        nl = nl.replace(d, g)
    nl = re.sub(r'(?<![a-z\d])a-(?=[a-zα-ω])', 'α-', nl)
    nl = re.sub(r'(?<![a-z\d])b-(?=[a-zα-ω])', 'β-', nl)
    nl = re.sub(r'(?<![a-z\d])g-(?=[a-zα-ω])', 'γ-', nl)
    return re.sub(r'\s+', ' ', nl).strip()


def read_excel_compounds(filepath: str) -> list:
    """
    Read one Excel file.
    Expected headers (row 1): 'compound name' | 'area percent'
    Data from row 2 onward.
    Returns list of dicts: {norm, original, area_pct}
    """
    df = pd.read_excel(filepath, header=0, engine='openpyxl')

    # Normalize column names for matching
    df.columns = [str(c).strip().lower() for c in df.columns]

    # Find compound name column
    name_col = None
    for col in df.columns:
        if 'compound' in col or 'name' in col:
            name_col = col
            break

    # Find area percent column
    area_col = None
    for col in df.columns:
        if 'area' in col or 'percent' in col or '%' in col:
            area_col = col
            break

    # Hard fallback: positional
    cols = list(df.columns)
    if name_col is None:
        name_col = cols[0]
    if area_col is None and len(cols) > 1:
        area_col = cols[1]

    if name_col is None or area_col is None:
        raise ValueError(f"Could not find required columns. Found: {cols}")

    rows = []
    for _, row in df.iterrows():
        raw_name = str(row[name_col]).strip()
        if not raw_name or raw_name.lower() in ('nan', '', 'compound name', 'compound', 'name'):
            continue
        try:
            area = float(str(row[area_col]).replace('%', '').replace(',', '').strip())
        except (ValueError, TypeError):
            continue
        rows.append({
            'norm'    : normalize(raw_name),
            'original': raw_name,
            'area_pct': area
        })
    return rows


# ── Step 1 : Read ALL 68 files ─────────────────────────────────────────────────
os.makedirs(OUT_DIR, exist_ok=True)

cardio_data    = {}
noncardio_data = {}

print("=" * 65)
print("  Reading Excel files ...")
print("=" * 65)

errors = []

for idx in range(1, N_CARDIO + 1):
    fname = os.path.join(MINE_DIR, f"cardio_{idx}.xlsx")
    if not os.path.exists(fname):
        fname = os.path.join(MINE_DIR, f"cardio_{idx}.xls")
    try:
        rows = read_excel_compounds(fname)
        cardio_data[idx] = rows
        print(f"  OK  cardio_{idx:<4}  ->  {len(rows):>4} compounds")
    except FileNotFoundError:
        errors.append(f"MISSING: cardio_{idx}.xlsx")
        cardio_data[idx] = []
        print(f"  XX  cardio_{idx:<4}  ->  FILE NOT FOUND")
    except Exception as e:
        errors.append(f"ERROR cardio_{idx}: {e}")
        cardio_data[idx] = []
        print(f"  XX  cardio_{idx:<4}  ->  ERROR: {e}")

for idx in range(1, N_NONCARDIO + 1):
    fname = os.path.join(MINE_DIR, f"noncardio_{idx}.xlsx")
    if not os.path.exists(fname):
        fname = os.path.join(MINE_DIR, f"noncardio_{idx}.xls")
    try:
        rows = read_excel_compounds(fname)
        noncardio_data[idx] = rows
        print(f"  OK  noncardio_{idx:<4}  ->  {len(rows):>4} compounds")
    except FileNotFoundError:
        errors.append(f"MISSING: noncardio_{idx}.xlsx")
        noncardio_data[idx] = []
        print(f"  XX  noncardio_{idx:<4}  ->  FILE NOT FOUND")
    except Exception as e:
        errors.append(f"ERROR noncardio_{idx}: {e}")
        noncardio_data[idx] = []
        print(f"  XX  noncardio_{idx:<4}  ->  ERROR: {e}")


# ── Step 2 : Build global presence maps ───────────────────────────────────────
cardio_stats    = {}
noncardio_stats = {}

for idx, rows in cardio_data.items():
    seen = set()
    for r in rows:
        n = r['norm']
        if n in seen:
            continue
        seen.add(n)
        if n not in cardio_stats:
            cardio_stats[n] = {'sum_area': 0.0, 'count': 0, 'original': r['original']}
        cardio_stats[n]['sum_area'] += r['area_pct']
        cardio_stats[n]['count']    += 1

for idx, rows in noncardio_data.items():
    seen = set()
    for r in rows:
        n = r['norm']
        if n in seen:
            continue
        seen.add(n)
        if n not in noncardio_stats:
            noncardio_stats[n] = {'sum_area': 0.0, 'count': 0, 'original': r['original']}
        noncardio_stats[n]['sum_area'] += r['area_pct']
        noncardio_stats[n]['count']    += 1


def selectivity_score(norm: str) -> float:
    """
    Selectivity = (sum_area%_cardio / 34) - (sum_area%_noncardio / 34)
    Missing plants treated as 0 area%.
    """
    c_sum = cardio_stats[norm]['sum_area']    if norm in cardio_stats    else 0.0
    n_sum = noncardio_stats[norm]['sum_area'] if norm in noncardio_stats else 0.0
    return round((c_sum / N_CARDIO) - (n_sum / N_NONCARDIO), 6)


# ── Step 3 : Write one JSON per Excel file ─────────────────────────────────────
print("\n" + "=" * 65)
print("  Writing per-Excel JSON files ...")
print("=" * 65)

total_records = 0

def make_records(rows: list) -> list:
    records = []
    for r in rows:
        n     = r['norm']
        sel   = selectivity_score(n)
        c_ct  = cardio_stats[n]['count']    if n in cardio_stats    else 0
        nc_ct = noncardio_stats[n]['count'] if n in noncardio_stats else 0
        records.append({
            "compound_name"         : r['original'],
            "area_percent"          : round(r['area_pct'], 4),
            "selectivity_score"     : sel,
            "cardio_plant_count"    : c_ct,
            "noncardio_plant_count" : nc_ct
        })
    return records

for idx in range(1, N_CARDIO + 1):
    records  = make_records(cardio_data[idx])
    out_path = os.path.join(OUT_DIR, f"cardio_{idx}.json")
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    total_records += len(records)
    print(f"  OK  cardio_{idx}.json   ->  {len(records)} records")

for idx in range(1, N_NONCARDIO + 1):
    records  = make_records(noncardio_data[idx])
    out_path = os.path.join(OUT_DIR, f"noncardio_{idx}.json")
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    total_records += len(records)
    print(f"  OK  noncardio_{idx}.json  ->  {len(records)} records")


# ── Step 4 : Grand SUMMARY_ALL.json ───────────────────────────────────────────
all_norms = set(cardio_stats) | set(noncardio_stats)
summary   = {}
for n in sorted(all_norms):
    orig = (cardio_stats.get(n) or noncardio_stats.get(n))['original']
    summary[orig] = {
        "selectivity_score"     : selectivity_score(n),
        "cardio_plant_count"    : cardio_stats[n]['count']    if n in cardio_stats    else 0,
        "noncardio_plant_count" : noncardio_stats[n]['count'] if n in noncardio_stats else 0
    }

summary_path = os.path.join(OUT_DIR, "SUMMARY_ALL.json")
with open(summary_path, 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)


# ── Final report ───────────────────────────────────────────────────────────────
pos = sum(1 for v in summary.values() if v['selectivity_score'] >  0)
neu = sum(1 for v in summary.values() if v['selectivity_score'] == 0)
neg = sum(1 for v in summary.values() if v['selectivity_score'] <  0)

print("\n" + "=" * 65)
print("  COMPLETE")
print("=" * 65)
print(f"  Unique compounds (global)          : {len(all_norms)}")
print(f"  Total records across 68 JSON files : {total_records}")
print(f"  Cardio-selective  (sel > 0)        : {pos}")
print(f"  Neutral           (sel = 0)        : {neu}")
print(f"  Non-cardio        (sel < 0)        : {neg}")
print(f"\n  Output folder : {OUT_DIR}")
print(f"  Summary file  : SUMMARY_ALL.json")

print("\n  Top 10 cardio-selective compounds:")
top = sorted(summary.items(), key=lambda x: x[1]['selectivity_score'], reverse=True)[:10]
for name, info in top:
    print(f"    {info['selectivity_score']:+.4f}  C={info['cardio_plant_count']}  NC={info['noncardio_plant_count']}  {name}")

print("\n  Top 10 non-cardio-selective compounds:")
bot = sorted(summary.items(), key=lambda x: x[1]['selectivity_score'])[:10]
for name, info in bot:
    print(f"    {info['selectivity_score']:+.4f}  C={info['cardio_plant_count']}  NC={info['noncardio_plant_count']}  {name}")

if errors:
    print(f"\n  WARNING - Issues encountered ({len(errors)}):")
    for e in errors:
        print(f"     {e}")
else:
    print("\n  No errors encountered.")
