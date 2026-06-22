"""
build_cpi_features.py — exact formulas from specification

SELECTIVITY: sel = (cardio_count/34) - (noncardio_count/34)
  sel > 0 → selective, sel <= 0 → not selective

FEATURE 1 — sel_cpi_norm:
  contribution = area × ev_score × abundance_weight × (1 + sel)  [only if sel>0 AND ev>0]
  raw_cpi = sum of contributions
  sel_cpi_norm = (raw_cpi - min_train) / (max_train - min_train) × 10

FEATURE 2 — sel_area_pct:
  For sel > 0: add full area if ev>0, else add area × 0.5
  sel_area_pct = sum of above

FEATURE 3 — pct_selective:
  pct_selective = selective_count / total_count

Run: python build_cpi_features.py
"""

import json, os, re

BASE          = r"C:\Users\sushm\OneDrive\Desktop\cpi_project"
CARDIO_DB     = os.path.join(BASE, "data", "databases", "cardio_db.json")
NONCARDIO_DB  = os.path.join(BASE, "data", "databases", "noncardio_db.json")
EVIDENCE_FILE = os.path.join(BASE, "data", "evidence_db", "compound_evidence_db.json")
SEL_FILE      = os.path.join(BASE, "data", "model", "compound_selectivity.json")
OUT_FEAT      = os.path.join(BASE, "data", "features", "plant_features_db.json")
OUT_CPD       = os.path.join(BASE, "data", "features", "compound_cpi_db.json")
OUT_META      = os.path.join(BASE, "data", "features", "model_meta.json")

def normalize(name):
    GREEK = {'.alpha.':'α','.beta.':'β','.gamma.':'γ','.delta.':'δ'}
    nl = str(name).strip().lower()
    for d,g in GREEK.items(): nl = nl.replace(d,g)
    nl = re.sub(r'(?<![a-z\d])a-(?=[a-zα-ω])','α-',nl)
    nl = re.sub(r'(?<![a-z\d])b-(?=[a-zα-ω])','β-',nl)
    nl = re.sub(r'(?<![a-z\d])g-(?=[a-zα-ω])','γ-',nl)
    return re.sub(r'\s+',' ',nl).strip()

def abundance_weight(area):
    if area > 5.0:  return 1.0
    if area > 2.0:  return 0.8
    if area > 0.5:  return 0.5
    return 0.3

# ── Load ───────────────────────────────────────────────────────
print("Loading databases...")
with open(CARDIO_DB,     encoding='utf-8') as f: cardio    = json.load(f)
with open(NONCARDIO_DB,  encoding='utf-8') as f: noncardio = json.load(f)
with open(EVIDENCE_FILE, encoding='utf-8') as f: ev_raw    = json.load(f)
with open(SEL_FILE,      encoding='utf-8') as f: sel_raw   = json.load(f)

# Build EVIDENCE lookup — all key variants, plain int score
EVIDENCE = {}
def add_ev(name, score):
    for k in [normalize(name), name.strip().lower(), name.strip()]:
        if k and k not in EVIDENCE: EVIDENCE[k] = int(score)

if isinstance(ev_raw, list):
    for e in ev_raw: add_ev(e.get('compound_name',''), e.get('evidence_score',0))
else:
    for cn,val in ev_raw.items():
        add_ev(cn, val.get('evidence_score',0) if isinstance(val,dict) else val)

# Build SELECTIVITY lookup — store FULL dict to access selectivity_score
SELECTIVITY = {}
def add_sel(name, val):
    for k in [normalize(name), name.strip().lower(), name.strip()]:
        if k and k not in SELECTIVITY: SELECTIVITY[k] = val

for cn,val in sel_raw.items(): add_sel(cn, val)

print(f"  Evidence DB: {len(EVIDENCE)} keys")
print(f"  Selectivity DB: {len(SELECTIVITY)} keys")

def get_ev(name):
    for k in [normalize(name), name.strip().lower(), name.strip()]:
        if k in EVIDENCE: return EVIDENCE[k]
    return 0

def get_sel(name):
    for k in [normalize(name), name.strip().lower(), name.strip()]:
        if k in SELECTIVITY:
            v = SELECTIVITY[k]
            return float(v.get('selectivity_score',0.0)) if isinstance(v,dict) else float(v)
    return 0.0  # not in DB → treat as 0

# ── Compute features ───────────────────────────────────────────
def compute_features(plant_id, compounds, label):
    raw_cpi = sel_area = 0.0
    sel_count = 0
    total = len(compounds)
    details = []

    for entry in compounds:
        name = entry.get('compound_name','').strip()
        area = float(entry.get('area_percent', 0))
        if not name or area <= 0: continue

        ev  = get_ev(name)
        sel = get_sel(name)
        wt  = abundance_weight(area)

        is_sel = sel >= 0# only positive sel = cardio-selective

        if is_sel:
            sel_count += 1
            # Feature 1: CPI — only if ev > 0
            cpi_contrib = area * ev * wt * (1.0 + sel) if ev > 0 else 0.0
            raw_cpi    += cpi_contrib
            # Feature 2: area — full if ev>0, half if ev=0
            sel_area   += area if ev > 0 else area * 0.5
        else:
            cpi_contrib = 0.0

        details.append({
            'compound_name': name,
            'area_percent':  round(area,4),
            'ev_score':      ev,
            'selectivity':   round(sel,6),
            'abund_weight':  wt,
            'cpi_contrib':   round(cpi_contrib,6),
            'is_selective':  is_sel,
        })

    # Feature 3: pct_selective = selective_count / total_count
    pct_selective = sel_count / total if total > 0 else 0.0

    return {
        'plant':         plant_id,
        'label':         label,
        'raw_cpi':       raw_cpi,
        'sel_area_pct':  round(sel_area,4),
        'pct_selective': round(pct_selective,4),
        'n_compounds':   total,
        'n_selective':   sel_count,
    }, details

# ── Run for all 68 plants ──────────────────────────────────────
print("\nComputing features for all 68 plants...")
all_features, all_cpd = [], {}

for pid, cpds in cardio.items():
    f,d = compute_features(pid, cpds, 'Cardio')
    all_features.append(f); all_cpd[pid] = d

for pid, cpds in noncardio.items():
    f,d = compute_features(pid, cpds, 'Non-cardio')
    all_features.append(f); all_cpd[pid] = d

# ── Normalize CPI to 0-10 ──────────────────────────────────────
raw_cpis  = [f['raw_cpi'] for f in all_features]
MIN_TRAIN = min(raw_cpis)
MAX_TRAIN = max(raw_cpis)
print(f"  Raw CPI range: {MIN_TRAIN:.4f} → {MAX_TRAIN:.4f}")

for f in all_features:
    f['sel_cpi_norm'] = round(
        (f['raw_cpi'] - MIN_TRAIN) / (MAX_TRAIN - MIN_TRAIN) * 10, 6
    ) if MAX_TRAIN > MIN_TRAIN else 0.0

# ── Print separation ───────────────────────────────────────────
c  = [f for f in all_features if f['label']=='Cardio']
nc = [f for f in all_features if f['label']=='Non-cardio']
avg = lambda lst,k: sum(x[k] for x in lst)/len(lst)

print(f"\n  Feature separation check:")
print(f"  {'Feature':<20} {'Cardio':>10} {'Non-Cardio':>12} {'Diff':>10}")
print(f"  {'-'*55}")
for key in ['sel_cpi_norm','sel_area_pct','pct_selective']:
    ca,na = avg(c,key),avg(nc,key)
    print(f"  {key:<20} {ca:>10.4f} {na:>12.4f} {ca-na:>+10.4f}")

ca_cpi = avg(c,'sel_cpi_norm'); na_cpi = avg(nc,'sel_cpi_norm')
ca_area= avg(c,'sel_area_pct')
if ca_area > 80:
    print("\n  ⚠ sel_area_pct cardio > 80% — selectivity DB may have too many positives")
    print("    Your selectivity formula (cardio/34 - noncardio/34) gives sel>0 for")
    print("    any compound appearing even in 1 cardio plant and 0 non-cardio plants.")
    print("    This is mathematically correct but biologically lenient.")
elif ca_cpi - na_cpi >= 1.0:
    print("\n  ✓ Good separation between classes")
else:
    print("\n  ⚠ Low separation — check evidence scores")

# ── Save ───────────────────────────────────────────────────────
os.makedirs(os.path.dirname(OUT_FEAT), exist_ok=True)
with open(OUT_FEAT,'w',encoding='utf-8') as f: json.dump(all_features,f,indent=2,ensure_ascii=False)
with open(OUT_CPD, 'w',encoding='utf-8') as f: json.dump(all_cpd,f,indent=2,ensure_ascii=False)
with open(OUT_META,'w',encoding='utf-8') as f:
    json.dump({'min_train_cpi':MIN_TRAIN,'max_train_cpi':MAX_TRAIN,
               'n_plants':len(all_features),'feature_names':['sel_cpi_norm','sel_area_pct','pct_selective']},
              f,indent=2)

print(f"\n✓ plant_features_db.json → {len(all_features)} plants")
print(f"✓ compound_cpi_db.json saved")
print(f"✓ model_meta.json saved (min={MIN_TRAIN:.4f}, max={MAX_TRAIN:.4f})")
print("Next step: python retrain_3features.py")