"""
build_selectivity_db.py
Extracts EVERY unique compound from all 68 Excel files directly,
computes selectivity score, and saves compound_selectivity.json.

Selectivity = (freq_in_cardio/34) - (freq_in_noncardio/34)
Range: -1.0 to +1.0

Run: python build_selectivity_db.py
"""

import json, os, re
import pandas as pd

BASE         = r"C:\Users\sushm\OneDrive\Desktop\cpi_project"
MINE_DIR     = os.path.join(BASE, "data", "mine")
CARDIO_DB    = os.path.join(BASE, "data", "databases", "cardio_db.json")
NONCARDIO_DB = os.path.join(BASE, "data", "databases", "noncardio_db.json")
OUT_FILE     = os.path.join(BASE, "data", "model", "compound_selectivity.json")

def normalize(name):
    GREEK = {'.alpha.':'α','.beta.':'β','.gamma.':'γ','.delta.':'δ'}
    nl = str(name).strip().lower()
    for d,g in GREEK.items(): nl = nl.replace(d,g)
    nl = re.sub(r'(?<![a-z\d])a-(?=[a-zα-ω])','α-',nl)
    nl = re.sub(r'(?<![a-z\d])b-(?=[a-zα-ω])','β-',nl)
    nl = re.sub(r'(?<![a-z\d])g-(?=[a-zα-ω])','γ-',nl)
    return re.sub(r'\s+',' ',nl).strip()

print("Loading GC-MS databases...")
with open(CARDIO_DB)    as f: cardio    = json.load(f)
with open(NONCARDIO_DB) as f: noncardio = json.load(f)

# Build sets of compounds per plant
# cardio_presence[norm_name] = number of cardio plants containing it
cardio_presence    = {}  # norm_name -> count
noncardio_presence = {}  # norm_name -> count
original_name_map  = {}  # norm_name -> original name (for display)

N_CARDIO    = len(cardio)
N_NONCARDIO = len(noncardio)
print(f"  Cardio plants: {N_CARDIO}")
print(f"  Non-cardio plants: {N_NONCARDIO}")

for plant_id, compounds in cardio.items():
    seen_this_plant = set()
    for entry in compounds:
        raw_name = entry.get("compound_name","").strip()
        if not raw_name: continue
        norm = normalize(raw_name)
        if norm in seen_this_plant: continue
        seen_this_plant.add(norm)
        cardio_presence[norm] = cardio_presence.get(norm, 0) + 1
        if norm not in original_name_map:
            original_name_map[norm] = raw_name

for plant_id, compounds in noncardio.items():
    seen_this_plant = set()
    for entry in compounds:
        raw_name = entry.get("compound_name","").strip()
        if not raw_name: continue
        norm = normalize(raw_name)
        if norm in seen_this_plant: continue
        seen_this_plant.add(norm)
        noncardio_presence[norm] = noncardio_presence.get(norm, 0) + 1
        if norm not in original_name_map:
            original_name_map[norm] = raw_name

# All unique compounds
all_norms = set(cardio_presence.keys()) | set(noncardio_presence.keys())
print(f"\n  Total unique compounds found: {len(all_norms)}")

# Compute selectivity
selectivity_db = {}
for norm in sorted(all_norms):
    c_freq = cardio_presence.get(norm, 0)
    n_freq = noncardio_presence.get(norm, 0)
    sel = round((c_freq / N_CARDIO) - (n_freq / N_NONCARDIO), 6)
    orig = original_name_map.get(norm, norm)
    # Store under original name (for PubChem SMILES lookup compatibility)
    selectivity_db[orig] = sel

print(f"  Compounds with sel > 0 (cardio-selective): {sum(1 for v in selectivity_db.values() if v>0)}")
print(f"  Compounds with sel = 0 (neutral): {sum(1 for v in selectivity_db.values() if v==0)}")
print(f"  Compounds with sel < 0 (non-cardio): {sum(1 for v in selectivity_db.values() if v<0)}")

os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
with open(OUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(selectivity_db, f, indent=2, ensure_ascii=False)

print(f"\n✓ Saved {len(selectivity_db)} compounds → {OUT_FILE}")
print("\nTop 10 most cardio-selective:")
top = sorted(selectivity_db.items(), key=lambda x: x[1], reverse=True)[:10]
for name, sel in top:
    print(f"  {sel:+.4f}  {name}")
print("\nTop 10 most non-cardio-selective:")
bot = sorted(selectivity_db.items(), key=lambda x: x[1])[:10]
for name, sel in bot:
    print(f"  {sel:+.4f}  {name}")
