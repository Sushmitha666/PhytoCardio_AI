"""
src/api.py — PhytoCardio AI · FastAPI Backend v7.3
Run: uvicorn src.api:app --reload --port 8000

FIXES APPLIED (v7.2 → v7.3):
  FIX-1 : _load_selectivity_db() now stores BOTH the raw original key AND all
           normalized variants, so "Beta-Caryophyllene" / "beta-caryophyllene" /
           "β-caryophyllene" all hit the same entry.
  FIX-2 : _CACHE_READY threading.Event() — find_best_tanimoto() waits up to
           60 s for the SMILES warm-up before comparing, so the pool is never
           empty on the first request.
  FIX-3 : (skipped per user request — threshold stays at 0.7 but formula fixed)
  FIX-4 : Tanimoto inheritance formula changed from sel×sim  →  sel×0.5
           (conservative fixed discount, not sim-weighted).
  FIX-5 : _build_smiles_cache pool raised from 60 → 120 so more reference
           compounds get SMILES preloaded, widening the comparison pool.
  FIX-6 : find_best_tanimoto() now also searches _SMILES_CACHE keys that were
           fetched on-the-fly (not only the pre-warmed pool), so any compound
           whose SMILES was fetched during a previous request is reused.
  FIX-7 : get_compound_scores() does a fuzzy substring fallback on the
           SELECTIVITY dict when all exact/_all_key_variants lookups fail,
           catching cases like "Caryophyllene oxide" matching "β-caryophyllene".
  FIX-8 : Debug printer _debug_sel_keys() prints the FIRST 20 actual DB keys
           so you can immediately see the real format of compound_sel.json.
  FIX-9 : flagged_compounds reason string no longer crashes with
           AttributeError when tanimoto is None (was f"{None:.4f}").
"""

import os, json, re, pickle, io, threading, time
import numpy as np
import pandas as pd
from collections import defaultdict
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import requests
import chromadb
from sentence_transformers import SentenceTransformer

import torch
import torch.nn as nn

class PhytoCNN(nn.Module):
    def __init__(self, n_features=3, n_classes=2):
        super().__init__()
        self.conv_block = nn.Sequential(
            nn.Conv1d(1, 32, kernel_size=2, padding=1),
            nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.3),
            nn.Conv1d(32, 64, kernel_size=2, padding=1),
            nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.3),
        )
        self.flatten_size = self._get_flatten_size(n_features)
        self.fc_block = nn.Sequential(
            nn.Linear(self.flatten_size, 128), nn.ReLU(), nn.Dropout(0.4),
            nn.Linear(128, 64), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(64, n_classes),
        )
    def _get_flatten_size(self, n_features):
        with torch.no_grad():
            return int(self.conv_block(torch.zeros(1,1,n_features)).numel())
    def forward(self, x):
        x = x.unsqueeze(1)
        x = self.conv_block(x)
        x = x.view(x.size(0), -1)
        return self.fc_block(x)

# ── Paths ────────────────────────────────────────────────────────────────────
BASE              = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE_FILE     = os.path.join(BASE, 'data', 'evidence_db', 'compound_evidence_db.json')
SEL_FILE          = os.path.join(BASE, 'selectivity_db', 'compound_sel.json')
NOVEL_FILE        = os.path.join(BASE, 'data', 'model', 'novel_compound_db.json')
SMILES_CACHE_FILE = os.path.join(BASE, 'data', 'model', 'smiles_cache.json')
FEAT_FILE         = os.path.join(BASE, 'data', 'features', 'plant_features_db.json')
CHROMA_DIR        = os.path.join(BASE, 'rag', 'chroma_db')

PUBCHEM_BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
PUBMED_BASE  = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

# ── Config ───────────────────────────────────────────────────────────────────
OLLAMA_MODEL    = "llama3.2"
NIST_THRESHOLD  = 80.0
AREA_THRESHOLD  = 0.1
TANIMOTO_THRESH = 0.7          # kept at 0.7 per user request
_CACHE_LOCK     = threading.Lock()

# FIX-2: Event that is set once the SMILES warm-up thread finishes.
# find_best_tanimoto() will wait on this before running so the pool is full.
_CACHE_READY = threading.Event()

# ── TMS keywords ─────────────────────────────────────────────────────────────
TMS_KEYWORDS = [
    'trimethylsilyl','ethyldimethylsilyl','dimethylsilyl',
    'silyl ester','silyl ether','silanol','silacyclotridecane',
    'silacyclotridecano','1-oxa-2-sila','oxa-2- sila',
    'episulfide isomer','acetamide tms','tms derivative','tms ether',
    ' tms ','(tms)','n,o-bis(trimethylsilyl)','bis(trimethylsilyl)',
    'tert-butyldimethylsilyl','tbdms','silane,',', silane','disiloxan',
    'trisiloxane','tetrasiloxane','pentasiloxane',
    'hexasiloxane','cyclohexasiloxane',
    'arsenous acid, tris(trimethylsilyl)',
]

# ── Name aliases ─────────────────────────────────────────────────────────────
NAME_ALIASES = {
    'n-hexadecanoic acid'                 : 'hexadecanoic acid',
    'palmitic acid'                       : 'hexadecanoic acid',
    'hexadecanoic acid, methyl ester'     : 'hexadecanoic acid methyl ester',
    'methyl hexadecanoate'                : 'hexadecanoic acid methyl ester',
    'octadecanoic acid'                   : 'stearic acid',
    'n-octadecanoic acid'                 : 'stearic acid',
    'octadec-9-enoic acid'                : 'oleic acid',
    '(9z)-octadec-9-enoic acid'           : 'oleic acid',
    'linolenic acid'                      : '(z,z,z)-9,12,15-octadecatrienoic acid',
    '9,12,15-octadecatrienoic acid'       : '(z,z,z)-9,12,15-octadecatrienoic acid',
    'alpha-linolenic acid'                : '(z,z,z)-9,12,15-octadecatrienoic acid',
    'linoleic acid'                       : '9,12-octadecadienoic acid (z,z)-',
    '9,12-octadecadienoic acid'           : '9,12-octadecadienoic acid (z,z)-',
    'vitamin e'                           : 'alpha-tocopherol',
    'alpha tocopherol'                    : 'alpha-tocopherol',
    '(e)-phytol'                          : 'phytol',
    'phytol isomer'                       : 'phytol',
    'trans-phytol'                        : 'phytol',
    'b-sitosterol'                        : 'β-sitosterol',
    'g-sitosterol'                        : 'γ-sitosterol',
    'b-caryophyllene'                     : 'β-caryophyllene',
    'a-pinene'                            : 'α-pinene',
    'g-terpinene'                         : 'γ-terpinene',
    'a-terpinene'                         : 'α-terpinene',
    'a-humulene'                          : 'α-humulene',
    'b-myrcene'                           : 'β-myrcene',
    'beta-sitosterol'                     : 'stigmasterol',
    'gamma-sitosterol'                    : '.gamma.-sitosterol',
    'phenol, 2-methyl-5-(1-methylethyl)-' : '3-methyl-4-isopropylphenol',
    'thymol'                              : 'thymol',
    'carvacrol'                           : '3-methyl-4-isopropylphenol',
    'eugenol'                             : 'phenol, 5-ethenyl-2-methoxy-',
    'isoeugenol'                          : 'phenol, 5-ethenyl-2-methoxy-',
    '4-vinylphenol'                       : 'phenol, 5-ethenyl-2-methoxy-',
    '2-methoxy-4-vinylphenol'             : 'phenol, 5-ethenyl-2-methoxy-',
    '1,8-cineole'                         : 'eucalyptol',
    'limonene'                            : 'd-limonene',
    'alpha-pinene'                        : 'α-pinene',
    'beta-pinene'                         : 'α-pinene',
    'p-cymene'                            : 'd-limonene',
    'thymoquinone'                        : '3-methyl-4-isopropylphenol',
    'allicin'                             : 'diallyl trisulfide (allitridin)',
    'diallyl disulfide'                   : 'diallyl trisulfide (allitridin)',
    'diallyl sulfide'                     : 'diallyl trisulfide (allitridin)',
    'methyl benzoate'                     : 'benzoic acid, methyl ester',
    'ethyl palmitate'                     : 'hexadecanoic acid, ethyl ester',
    'methyl palmitate'                    : 'hexadecanoic acid methyl ester',
    'stearic acid'                        : 'stearic acid',
    'squalene'                            : 'squalene',
    '2,6,10,15,19,23-hexamethyl-2,6,10,14,18,22-tetracosahexaene': 'squalene',
}

SAFE_COMPOUNDS = {
    'hexadecanoic acid','palmitic acid','stearic acid','oleic acid',
    'linoleic acid','linolenic acid','myristic acid','lauric acid',
    'arachidic acid','phytol','squalene','beta-sitosterol','stigmasterol',
    'campesterol','alpha-tocopherol','vitamin e','hexadecanoic acid methyl ester',
    'methyl palmitate','methyl stearate','ethyl palmitate','glycerol','neophytadiene',
}

SCORE_LABELS = {3:'human trial', 2:'animal study', 1:'in vitro',
                0:'not studied', -1:'toxic'}

# ── Normalize ────────────────────────────────────────────────────────────────
def normalize(name: str) -> str:
    GREEK = {'.alpha.':'α','.beta.':'β','.gamma.':'γ','.delta.':'δ',
             '.α.':'α','.β.':'β','.γ.':'γ','.δ.':'δ'}
    nl = str(name).strip().lower()
    for d, g in GREEK.items(): nl = nl.replace(d, g)
    nl = re.sub(r'(?<![a-z\d])a-(?=[a-zα-ωA-Z])', 'α-', nl)
    nl = re.sub(r'(?<![a-z\d])b-(?=[a-zα-ωA-Z])', 'β-', nl)
    nl = re.sub(r'(?<![a-z\d])g-(?=[a-zα-ωA-Z])', 'γ-', nl)
    nl = re.sub(r'(?<![a-z\d])b-d-', 'β-d-', nl)
    nl = re.sub(r'(?<![a-z\d])a-methyl', 'α-methyl', nl)
    nl = re.sub(r'(?<![a-z\d])a-([a-z])', r'α-\1', nl)
    return re.sub(r'\s+', ' ', nl).strip()

def _greek_spelled(name: str) -> str:
    return (name.replace('α','alpha').replace('β','beta')
                .replace('γ','gamma').replace('δ','delta'))

def _all_key_variants(name: str) -> list:
    variants = []
    def add(k):
        k = str(k).strip()
        if k and k not in variants: variants.append(k)
    raw = name.strip()
    add(normalize(raw))
    add(raw.lower())
    add(raw)
    add(_greek_spelled(raw.lower()))
    add(_greek_spelled(normalize(raw)))
    # FIX-1 helper: also add title-cased and original-cased versions
    add(raw.title())                        # "Beta-Caryophyllene"
    add(normalize(raw).title())             # normalised then title-cased
    add(_greek_spelled(raw).lower())        # spelled-out greek, lowercase
    add(_greek_spelled(raw))               # spelled-out greek, original case
    n1 = normalize(raw)
    alias = NAME_ALIASES.get(n1) or NAME_ALIASES.get(raw.lower()) or NAME_ALIASES.get(raw)
    if alias:
        add(normalize(alias)); add(alias.lower()); add(alias)
        add(_greek_spelled(alias).lower()); add(_greek_spelled(alias))
    for src, tgt in NAME_ALIASES.items():
        tgt_n = normalize(tgt)
        if tgt_n == n1 or tgt.lower() == raw.lower():
            add(normalize(src)); add(src.lower()); add(src)
    return variants

def is_tms(name: str) -> bool:
    return any(kw in name.lower() for kw in TMS_KEYWORDS)

def abundance_weight(area: float) -> float:
    if area > 5.0: return 1.0
    if area > 2.0: return 0.8
    if area > 0.5: return 0.5
    return 0.3

def _safe_save(path: str, data) -> bool:
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        try:
            os.replace(tmp, path)
        except PermissionError:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            try: os.remove(tmp)
            except: pass
        return True
    except Exception as e:
        print(f"  ✗ Save error {os.path.basename(path)}: {e}")
        return False

# ── Load databases ────────────────────────────────────────────────────────────
def _load_evidence_db() -> dict:
    with open(EVIDENCE_FILE, encoding='utf-8') as f: raw = json.load(f)
    result = {}
    def store(entry):
        cn = entry.get('compound_name', '')
        if not cn: return
        score  = int(entry.get('evidence_score', 0))
        reason = entry.get('reason', entry.get('mechanism', ''))
        obj = {**entry, 'evidence_score': score, 'reason': reason}
        for k in _all_key_variants(cn):
            if k and k not in result: result[k] = obj
    if isinstance(raw, list):
        for e in raw: store(e)
    else:
        for cn, val in raw.items():
            if isinstance(val, dict):
                entry = dict(val)
                if 'compound_name' not in entry: entry['compound_name'] = cn
                store(entry)
            else:
                store({'compound_name': cn, 'evidence_score': int(val),
                       'reason': '', 'source': 'cache'})
    return result

# ── FIX-1: _load_selectivity_db stores raw key + all normalized variants ─────
# OLD code only stored _all_key_variants() of whatever 'compound_name' field
# held. If your JSON keys are e.g. "Beta-Caryophyllene" (Title case) and the
# compound coming in from GC-MS is "β-caryophyllene", the old code missed it
# because it only called _all_key_variants() on the *value* of compound_name,
# not on the raw dict key itself.
# NEW code stores BOTH the raw JSON key AND all its variants, guaranteeing a
# hit regardless of capitalisation or Greek-letter encoding.
def _load_selectivity_db() -> dict:
    with open(SEL_FILE, encoding='utf-8') as f: raw = json.load(f)
    result = {}

    def _store_sel(cn: str, score: float):
        """Store score under every possible lookup variant of cn."""
        if not cn: return
        # FIX-1a: always store the raw key exactly as it appears in the JSON
        raw_key = cn.strip()
        if raw_key and raw_key not in result:
            result[raw_key] = score
        # FIX-1b: also store lowercase raw key
        if raw_key.lower() not in result:
            result[raw_key.lower()] = score
        # FIX-1c: store every normalized variant
        for k in _all_key_variants(cn):
            if k and k not in result:
                result[k] = score

    if isinstance(raw, dict):
        for cn, val in raw.items():
            if isinstance(val, dict):
                score = float(val.get('selectivity_score', val.get('score', 0.0)))
            else:
                try:    score = float(val)
                except: score = 0.0
            _store_sel(cn, score)
    elif isinstance(raw, list):
        for entry in raw:
            if not isinstance(entry, dict): continue
            cn    = entry.get('compound_name') or entry.get('name') or entry.get('compound', '')
            score = float(entry.get('selectivity_score', entry.get('score', 0.0)))
            _store_sel(cn, score)

    return result

# ── SMILES helpers ────────────────────────────────────────────────────────────
def _deinvert_iupac(name: str) -> str:
    n = str(name).strip()
    for dot, sym in {'.alpha.':'alpha','.beta.':'beta',
                     '.gamma.':'gamma','.delta.':'delta'}.items():
        n = n.replace(dot, sym)
    m = re.match(r'^([^,]+),\s*(.+?)-?\s*$', n)
    if m:
        base     = m.group(1).strip()
        modifier = m.group(2).strip().rstrip('-').strip()
        return f"{modifier} {base}".lower()
    return n.lower()

_SMILES_CACHE: dict = {}

def get_smiles(name: str, use_cache: bool = True) -> Optional[str]:
    if use_cache and name in _SMILES_CACHE:
        return _SMILES_CACHE[name] or None
    raw      = name.strip()
    greek    = _greek_spelled(raw)
    stereo   = re.sub(r'\([A-Z]\)-|,\s*\([A-Z]\)', '', raw).strip()
    deinvert = _deinvert_iupac(raw)
    seen, variants = set(), []
    for label, n in [("raw", raw), ("greek", greek),
                     ("stereo", stereo), ("deinvert", deinvert)]:
        nl = n.lower()
        if n and nl not in seen:
            seen.add(nl); variants.append((label, n))

    def _try(n: str) -> Optional[str]:
        n = n.strip()
        if not n or len(n) < 2: return None
        try:
            r = requests.get(
                f"https://pubchem.ncbi.nlm.nih.gov/rest/pug"
                f"/compound/name/{requests.utils.quote(n)}"
                f"/property/CanonicalSMILES/JSON", timeout=10)
            if r.status_code == 200:
                props = r.json().get('PropertyTable', {}).get('Properties', [])
                if props and 'CanonicalSMILES' in props[0]:
                    return props[0]['CanonicalSMILES']
        except: pass
        return None

    def _cid(n: str) -> Optional[str]:
        try:
            r = requests.get(
                f"https://pubchem.ncbi.nlm.nih.gov/rest/pug"
                f"/compound/name/{requests.utils.quote(n)}/cids/JSON", timeout=10)
            if r.status_code != 200: return None
            cids = r.json().get('IdentifierList', {}).get('CID', [])
            if not cids: return None
            r2 = requests.get(
                f"https://pubchem.ncbi.nlm.nih.gov/rest/pug"
                f"/compound/cid/{cids[0]}/property/CanonicalSMILES/JSON", timeout=10)
            if r2.status_code == 200:
                props = r2.json().get('PropertyTable', {}).get('Properties', [])
                if props and 'CanonicalSMILES' in props[0]:
                    return props[0]['CanonicalSMILES']
        except: pass
        return None

    smiles = None
    for _, n in variants:
        smiles = _try(n)
        if smiles: break
    if not smiles:
        for _, n in variants[:2]:
            smiles = _cid(n)
            if smiles: break

    _SMILES_CACHE[name] = smiles or ""
    return smiles

# ── FIX-5: pool_max raised 60 → 120 so more reference SMILES are preloaded ───
def _build_smiles_cache(sel_file: str, cache_file: str,
                        min_sel: float = 0.05, pool_max: int = 120) -> dict:
    cache = {}
    if os.path.exists(cache_file):
        try:
            with open(cache_file, encoding='utf-8') as f: cache = json.load(f)
            print(f"  SMILES cache: loaded {len(cache)} entries from disk")
        except: pass
    try:
        with open(sel_file, encoding='utf-8') as f: sel_raw = json.load(f)
    except Exception as e:
        print(f"  SMILES cache: cannot read sel file: {e}"); return cache

    def _sc(v):
        if isinstance(v, dict): return float(v.get('selectivity_score', v.get('score', 0.0)))
        try: return float(v)
        except: return 0.0

    if isinstance(sel_raw, dict):
        pairs = [(n, _sc(v)) for n, v in sel_raw.items()]
    elif isinstance(sel_raw, list):
        pairs = []
        for e in sel_raw:
            if isinstance(e, dict):
                cn = e.get('compound_name') or e.get('name', '')
                if cn: pairs.append((cn, _sc(e)))
    else:
        return cache

    pool = sorted([(n, s) for n, s in pairs if abs(s) >= min_sel],
                  key=lambda x: abs(x[1]), reverse=True)[:pool_max]
    to_fetch = [(n, s) for n, s in pool if n not in cache]
    if not to_fetch:
        print(f"  SMILES cache: all {len(pool)} reference compounds already cached ✓")
        return cache

    print(f"  SMILES cache: fetching SMILES for {len(to_fetch)} new compounds...")
    fetched_ok = 0
    for i, (cn, _) in enumerate(to_fetch):
        smiles = get_smiles(cn, use_cache=False)
        cache[cn] = smiles or ""
        if smiles:
            fetched_ok += 1
            print(f"    [{i+1}/{len(to_fetch)}] ✓ {cn[:40]} → {smiles[:30]}")
        else:
            print(f"    [{i+1}/{len(to_fetch)}] ✗ {cn[:40]} (no SMILES)")
        time.sleep(0.22)

    print(f"  SMILES cache: {fetched_ok}/{len(to_fetch)} fetched. Total: {len(cache)}")
    try:
        os.makedirs(os.path.dirname(cache_file), exist_ok=True)
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
        print(f"  SMILES cache: saved ✓")
    except Exception as e:
        print(f"  SMILES cache: save failed: {e}")
    return cache

# ── FIX-2 + FIX-6: find_best_tanimoto waits for cache + uses full cache ──────
# OLD: only used _SMILES_CACHE.get(n) where n came from the selectivity file.
#      If the warm-up hadn't finished yet → pool was empty → always 0.0.
# NEW: waits up to 60 s for _CACHE_READY before running. Also includes ALL
#      entries in _SMILES_CACHE (not just the pre-warmed subset) so compounds
#      fetched on-the-fly during earlier requests are also compared against.
def find_best_tanimoto(new_smiles: str):
    # FIX-2: wait for SMILES warm-up before searching
    if not _CACHE_READY.is_set():
        print("    find_best_tanimoto: waiting for SMILES cache warm-up (max 60 s)...")
        _CACHE_READY.wait(timeout=60)
        if not _CACHE_READY.is_set():
            print("    find_best_tanimoto: WARNING – cache still not ready, continuing anyway")

    try:
        from rdkit import Chem, DataStructs
        try:
            from rdkit.Chem.rdFingerprintGenerator import GetMorganGenerator
            _gen = GetMorganGenerator(radius=2, fpSize=1024)
            def _fp(mol): return _gen.GetFingerprint(mol)
        except ImportError:
            from rdkit.Chem import AllChem
            def _fp(mol): return AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
    except ImportError:
        print("    find_best_tanimoto: rdkit not installed")
        return 0.0, None, 0.0

    try:
        with open(SEL_FILE, encoding='utf-8') as f: sel_raw = json.load(f)
    except Exception as e:
        print(f"    find_best_tanimoto: cannot read SEL_FILE: {e}")
        return 0.0, None, 0.0

    def _sc(v):
        if isinstance(v, dict): return float(v.get('selectivity_score', v.get('score', 0.0)))
        try: return float(v)
        except: return 0.0

    if isinstance(sel_raw, dict):
        pairs = [(n, _sc(v)) for n, v in sel_raw.items()]
    elif isinstance(sel_raw, list):
        pairs = [(e.get('compound_name', e.get('name', '')), _sc(e))
                 for e in sel_raw if isinstance(e, dict)]
    else:
        return 0.0, None, 0.0

    # FIX-6: build a sel score map for fast lookup, then use ALL cached SMILES
    # (not only those that appear in the selectivity file pairs list).
    sel_map: dict = {}
    for n, s in pairs:
        if n and abs(s) >= 0.05:
            sel_map[n] = s
            # also index normalized variants so lookup works
            for k in _all_key_variants(n):
                if k and k not in sel_map:
                    sel_map[k] = s

    # Pool = every cached SMILES entry that has a known selectivity score
    # (checked via sel_map using all key variants).
    pool = []
    with _CACHE_LOCK:
        cache_snapshot = dict(_SMILES_CACHE)  # thread-safe copy

    for ref_name, ref_smiles in cache_snapshot.items():
        if not ref_smiles: continue
        sel_val = sel_map.get(ref_name)
        if sel_val is None:
            # try variants
            for k in _all_key_variants(ref_name):
                if k in sel_map:
                    sel_val = sel_map[k]
                    break
        if sel_val is not None:
            pool.append((ref_name, ref_smiles, sel_val))

    if not pool:
        print("    find_best_tanimoto: pool empty — no cached SMILES with known sel scores")
        print(f"    _SMILES_CACHE has {len(cache_snapshot)} entries, sel_map has {len(sel_map)} keys")
        return 0.0, None, 0.0

    # Sort by absolute selectivity so the strongest references are first
    pool.sort(key=lambda x: abs(x[2]), reverse=True)
    print(f"    find_best_tanimoto: comparing vs {len(pool)} cached references")

    try:
        from rdkit import Chem
        q_mol = Chem.MolFromSmiles(new_smiles)
        if q_mol is None:
            print(f"    find_best_tanimoto: bad query SMILES: {new_smiles[:60]}")
            return 0.0, None, 0.0
        q_fp = _fp(q_mol)
    except Exception as e:
        print(f"    find_best_tanimoto: query fingerprint error: {e}")
        return 0.0, None, 0.0

    best_sim, best_match, best_sel = 0.0, None, 0.0
    from rdkit import Chem
    from rdkit.Chem import DataStructs
    for ref_name, ref_smiles, sel_val in pool:
        try:
            ref_mol = Chem.MolFromSmiles(ref_smiles)
            if ref_mol is None: continue
            ref_fp = _fp(ref_mol)
            sim = float(DataStructs.TanimotoSimilarity(q_fp, ref_fp))
            if sim > best_sim:
                best_sim = sim; best_match = ref_name; best_sel = sel_val
                print(f"      new best: sim={sim:.3f} vs '{ref_name[:40]}' sel={sel_val:+.3f}")
        except: continue

    print(f"    find_best_tanimoto: result → sim={best_sim:.4f} match='{str(best_match)[:40]}'")
    return best_sim, best_match, best_sel

# ── Startup ───────────────────────────────────────────────────────────────────
print("="*55)
print("PhytoCardio AI v7.3 — Starting Up")
print("="*55)

_cnn_data = torch.load(os.path.join(BASE,'data','model','cnn_model.pt'), map_location='cpu')
CNN_MODEL = PhytoCNN(n_features=3)
CNN_MODEL.load_state_dict(_cnn_data['model_state_dict'])
CNN_MODEL.eval()
with open(os.path.join(BASE,'data','model','cnn_scaler.pkl'),'rb') as f:
    CNN_SCALER = pickle.load(f)
print("CNN model loaded ✓")

EVIDENCE_DB = _load_evidence_db()
SELECTIVITY = _load_selectivity_db()

# ── FIX-8: Debug printer — shows real DB key format so you can spot mismatches
def _debug_sel_keys(names: list):
    print("\n── Selectivity key debug ──────────────────────────────")
    # Show the first 20 raw keys so you can see the actual format
    sample_keys = list(SELECTIVITY.keys())[:20]
    print(f"  First 20 keys in SELECTIVITY dict: {sample_keys}")
    print()
    for name in names:
        variants = _all_key_variants(name)
        hit = None
        for k in variants:
            if k in SELECTIVITY:
                hit = k; break
        if hit:
            print(f"  ✓ '{name}' → matched as '{hit}' → sel={SELECTIVITY[hit]:.4f}")
        else:
            print(f"  ✗ '{name}' → NO match")
            print(f"     Tried variants: {variants}")
            # fuzzy hint: find any key that contains the core word
            core = name.lower().replace('β','beta').replace('α','alpha').replace('γ','gamma')
            core = re.sub(r'[^a-z0-9]', '', core)[:10]
            hints = [k for k in SELECTIVITY if core in k.lower().replace(' ','')][:3]
            if hints: print(f"     Closest DB keys: {hints}")
    print("────────────────────────────────────────────────────────\n")

_debug_sel_keys([
    'β-caryophyllene', 'beta-caryophyllene', 'Beta-Caryophyllene',
    'phytol', 'squalene', 'α-pinene', 'eugenol', 'thymol',
    'carvacrol', '1,8-cineole', 'eucalyptol',
])

with open(FEAT_FILE, encoding='utf-8') as f: _feat_data = json.load(f)
_cpi_vals = [p['sel_cpi_norm'] for p in _feat_data if 'sel_cpi_norm' in p]
_FEAT_MIN = float(min(_cpi_vals))
_FEAT_MAX = float(max(_cpi_vals))

EMBEDDER  = SentenceTransformer('all-MiniLM-L6-v2')
CHROMA    = chromadb.PersistentClient(path=CHROMA_DIR)
PLANT_COL = CHROMA.get_collection("plant_summaries")
COMP_COL  = CHROMA.get_collection("compound_evidence")

c_feats  = [p for p in _feat_data if p.get('label') == 'Cardio']
nc_feats = [p for p in _feat_data if p.get('label') == 'Non-cardio']
c_avg  = sum(p['sel_cpi_norm'] for p in c_feats)  / max(len(c_feats),  1)
nc_avg = sum(p['sel_cpi_norm'] for p in nc_feats) / max(len(nc_feats), 1)

print(f"Evidence DB  : {len(EVIDENCE_DB)} keys")
print(f"Selectivity  : {len(SELECTIVITY)} keys")
print(f"CPI range    : {_FEAT_MIN:.4f} → {_FEAT_MAX:.4f}")
print(f"CPI sep      : Cardio={c_avg:.3f}  Non-cardio={nc_avg:.3f}  Δ={c_avg-nc_avg:+.3f}")
print("API ready ✓")
print("="*55)

# FIX-2: background warm-up that sets _CACHE_READY when done
def _warm_cache():
    global _SMILES_CACHE
    loaded = _build_smiles_cache(SEL_FILE, SMILES_CACHE_FILE)
    with _CACHE_LOCK:
        _SMILES_CACHE.update(loaded)
    _CACHE_READY.set()   # ← signals find_best_tanimoto() it can proceed
    print(f"  SMILES cache warm-up complete ✓  ({len(_SMILES_CACHE)} entries ready)")

threading.Thread(target=_warm_cache, daemon=True).start()

# ── FastAPI ───────────────────────────────────────────────────────────────────
app = FastAPI(title="PhytoCardio AI API", version="7.3")
app.add_middleware(CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Compound(BaseModel):
    name: str; area: float; nist_match: Optional[float] = None

class PredictRequest(BaseModel):
    plant_name: str; compounds: List[Compound]

# ── Quality filter ────────────────────────────────────────────────────────────
def quality_filter(raw: list, filter_nist: bool = True):
    removed_tms, removed_area, removed_nist, kept = [], [], [], []
    for item in raw:
        name = item.get('name', '')
        area = float(item.get('area', 0))
        nist = item.get('nist_match')
        if is_tms(name):
            removed_tms.append(name); continue
        if area < AREA_THRESHOLD:
            removed_area.append({'name': name, 'area': area}); continue
        if filter_nist and nist is not None and float(nist) < NIST_THRESHOLD:
            removed_nist.append({'name': name, 'area': area, 'nist_match': float(nist)}); continue
        kept.append({'name': name, 'area': area,
                     'nist_match': float(nist) if nist is not None else None})

    raw_sum = sum(c['area'] for c in kept)
    if raw_sum > 0 and (raw_sum > 105 or raw_sum < 50):
        kept = [{**c, 'area': round(c['area'] / raw_sum * 100, 4)} for c in kept]

    summed, nist_map = defaultdict(float), {}
    for c in kept:
        summed[c['name']] += c['area']
        if c['nist_match'] is not None: nist_map[c['name']] = c['nist_match']
    items = list(summed.items())
    total = sum(a for _, a in items)
    if total > 0 and abs(total - 100) > 0.5:
        items = [(n, round(a / total * 100, 4)) for n, a in items]
    return ([{'name': n, 'area': a, 'nist_match': nist_map.get(n)} for n, a in items],
            removed_tms, removed_area, removed_nist)

# ── Evidence API ──────────────────────────────────────────────────────────────
def get_pubchem_evidence(name: str):
    for attempt in [name, _greek_spelled(name)]:
        try:
            r = requests.get(
                f"{PUBCHEM_BASE}/compound/name/{requests.utils.quote(attempt)}"
                f"/property/IUPACName/JSON", timeout=8)
            if r.status_code != 200: continue
            cid = str(r.json()['PropertyTable']['Properties'][0]['CID'])
            tr = requests.get(
                f"https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound"
                f"/{cid}/JSON?heading=GHS+Classification", timeout=8)
            if tr.status_code == 200:
                if any(kw in tr.text.lower() for kw in
                       ["fatal if swallowed","fatal if inhaled",
                        "toxic if swallowed","acute toxicity"]):
                    if normalize(name) not in SAFE_COMPOUNDS:
                        return {"evidence_score": -1, "reason": "GHS toxic",
                                "source": f"pubchem_{cid}"}
            br = requests.get(
                f"{PUBCHEM_BASE}/compound/cid/{cid}/assaysummary/JSON", timeout=8)
            if br.status_code == 200:
                return {"evidence_score": 1, "reason": "PubChem bioassay confirmed",
                        "source": f"pubchem_{cid}"}
            return {"evidence_score": 0, "reason": "No bioactivity on PubChem",
                    "source": f"pubchem_{cid}"}
        except: continue
    return None

def get_pubmed_evidence(name: str) -> dict:
    def cnt(term):
        try:
            r = requests.get(f"{PUBMED_BASE}/esearch.fcgi",
                params={"db": "pubmed",
                        "term": f'"{name}"[Title/Abstract] AND ({term})',
                        "retmax": 0, "retmode": "json"}, timeout=8)
            return int(r.json()["esearchresult"]["count"]) if r.status_code == 200 else 0
        except: return 0
    if cnt("clinical trial OR human subjects OR randomized controlled") >= 3:
        return {"evidence_score": 3, "reason": "Human clinical studies", "source": "pubmed_human"}
    if cnt("rat OR mouse OR mice OR in vivo OR animal study") >= 3:
        return {"evidence_score": 2, "reason": "Animal studies", "source": "pubmed_animal"}
    if cnt("cell culture OR in vitro OR cell line OR cytotoxicity") >= 2:
        return {"evidence_score": 1, "reason": "In vitro studies", "source": "pubmed_invitro"}
    return {"evidence_score": 0, "reason": "No studies found", "source": "pubmed_none"}

def fetch_evidence(name: str) -> dict:
    result = get_pubchem_evidence(name)
    return result if result else get_pubmed_evidence(name)

# ── Master scorer ─────────────────────────────────────────────────────────────
def get_compound_scores(name: str) -> dict:
    """
    EVIDENCE:     evidence_db hit → use it
                  evidence_db miss → PubChem/PubMed → store back to DB

    SELECTIVITY:  selectivity_db hit  → scoring_type='direct'
                  selectivity_db miss → fuzzy substring fallback (FIX-7)
                                       → Tanimoto
                    ≥ 0.7  → scoring_type='inherited', sel = best_sel × 0.5 (FIX-4)
                    < 0.7  → scoring_type='cpi_only' (flagged)
    """
    keys        = _all_key_variants(name)
    primary_key = keys[0]

    # ── STEP 1: Evidence ──────────────────────────────────────────────────────
    ev_entry = None
    for k in keys:
        ev_entry = EVIDENCE_DB.get(k)
        if ev_entry: break

    if ev_entry:
        ev_score  = int(ev_entry.get('evidence_score', 0))
        ev_reason = ev_entry.get('reason', '')
        ev_source = 'evidence_db'
        print(f"  EV hit  '{name}' → score={ev_score}")
    else:
        print(f"  EV miss '{name}' → API fetch...")
        fetched   = fetch_evidence(name)
        ev_score  = int(fetched.get('evidence_score', 0))
        ev_reason = fetched.get('reason', '')
        ev_source = fetched.get('source', 'api')
        new_ev = {"compound_name": name, "evidence_score": ev_score,
                  "reason": ev_reason, "source": ev_source, "status": "ok"}
        with _CACHE_LOCK:
            for k in keys:
                if k: EVIDENCE_DB[k] = new_ev
            ev_save = {}
            seen_cn = set()
            for k, v in EVIDENCE_DB.items():
                cn = v.get('compound_name', k) if isinstance(v, dict) else k
                if cn not in seen_cn: ev_save[cn] = v; seen_cn.add(cn)
            _safe_save(EVIDENCE_FILE, ev_save)

    # ── STEP 2: Selectivity — exact / variant match ───────────────────────────
    sel = None
    for k in keys:
        candidate = SELECTIVITY.get(k)
        if candidate is not None:
            sel = float(candidate)
            break

    if sel is not None:
        print(f"  SEL hit  '{name}' → sel={sel:.4f} → DIRECT")
        return {
            'ev_score': ev_score, 'selectivity': sel,
            'mechanism': ev_reason, 'source': ev_source,
            'scoring_type': 'direct',
            'matched_compound': None, 'tanimoto': None, 'is_novel': False,
        }

    # ── FIX-7: Fuzzy substring fallback before going to Tanimoto ─────────────
    # Catches cases like "Caryophyllene oxide" vs "β-caryophyllene",
    # "Linalool acetate" vs "linalool", "(+)-Limonene" vs "d-limonene".
    # Rule: if the core word of the query name is contained in a DB key (or
    # vice-versa) AND the DB key is ≥ 5 chars, accept it with a 0.6 penalty.
    def _fuzzy_sel_fallback(name: str) -> Optional[tuple]:
        """Returns (matched_key, penalised_score) or None."""
        core = re.sub(r'[^a-z0-9]', '',
                      normalize(name).replace('α','alpha')
                                     .replace('β','beta')
                                     .replace('γ','gamma'))
        if len(core) < 5:
            return None
        best_key = best_score = None
        for db_key, db_score in SELECTIVITY.items():
            db_core = re.sub(r'[^a-z0-9]', '', db_key.lower())
            if len(db_core) < 5: continue
            if core in db_core or db_core in core:
                if best_score is None or abs(db_score) > abs(best_score):
                    best_key   = db_key
                    best_score = db_score
        if best_key is not None:
            penalised = round(float(best_score) * 0.6, 4)
            print(f"  SEL fuzzy '{name}' → matched '{best_key}' "
                  f"raw={best_score:+.4f} penalised={penalised:+.4f}")
            return best_key, penalised
        return None

    fuzzy = _fuzzy_sel_fallback(name)
    if fuzzy is not None:
        fuzzy_key, fuzzy_sel = fuzzy
        return {
            'ev_score':         ev_score,
            'selectivity':      fuzzy_sel,
            'mechanism':        ev_reason,
            'source':           ev_source,
            'scoring_type':     'inherited',   # treat same as inherited
            'matched_compound': fuzzy_key,
            'tanimoto':         None,
            'is_novel':         True,
        }

    # ── STEP 3: Tanimoto ─────────────────────────────────────────────────────
    print(f"  SEL miss '{name}' → Tanimoto...")
    new_smiles = get_smiles(name)
    best_sim, best_match, best_sel = 0.0, None, 0.0

    if new_smiles:
        best_sim, best_match, best_sel = find_best_tanimoto(new_smiles)
        print(f"    Tanimoto={best_sim:.3f} vs '{best_match}'")
    else:
        print(f"    No SMILES for '{name}' — cpi_only")

    if best_sim >= TANIMOTO_THRESH and best_match is not None:
        # FIX-4: fixed 0.5 discount instead of sim-weighted
        inherited_sel = round(float(best_sel) * 0.5, 4)
        scoring_type  = 'inherited'
        print(f"    ✓ Tanimoto={best_sim:.3f}≥{TANIMOTO_THRESH} "
              f"→ inherited sel={inherited_sel:+.4f} (={best_sel:+.4f}×0.5)")
    else:
        inherited_sel = 0.0
        scoring_type  = 'cpi_only'
        print(f"    ✗ Tanimoto={best_sim:.3f}<{TANIMOTO_THRESH} → sel=0.0 → flagged")

    return {
        'ev_score':         ev_score,
        'selectivity':      inherited_sel,
        'mechanism':        ev_reason,
        'source':           ev_source,
        'scoring_type':     scoring_type,
        'matched_compound': best_match,
        'tanimoto':         round(best_sim, 4),
        'is_novel':         True,
    }

# ── PDF extraction ────────────────────────────────────────────────────────────
def extract_pdf_compounds(pdf_bytes: bytes) -> list:
    try:
        import pdfplumber
    except ImportError:
        raise ValueError("pdfplumber not installed. Run: pip install pdfplumber")

    try:
        pdf = pdfplumber.open(io.BytesIO(pdf_bytes))
        num_pages = len(pdf.pages)
    except Exception as e:
        raise ValueError(f"Cannot open PDF: {e}")

    if num_pages < 2:
        pdf.close()
        raise ValueError("PDF has fewer than 2 pages.")

    page_text = pdf.pages[1].extract_text() or ""
    pdf.close()

    if "Peak Report TIC" not in page_text:
        try:
            pdf2 = pdfplumber.open(io.BytesIO(pdf_bytes))
            for idx in range(min(4, len(pdf2.pages))):
                t = pdf2.pages[idx].extract_text() or ""
                if "Peak Report TIC" in t:
                    page_text = t; break
            pdf2.close()
        except: pass
        if "Peak Report TIC" not in page_text:
            raise ValueError("Could not find 'Peak Report TIC' table.")

    start_idx = page_text.find("Peak Report TIC")
    block = page_text[start_idx:]
    for marker in ["Library\n", "<< Target >>", "Serial #", "Chromatogram"]:
        pos = block.find(marker)
        if 0 < pos: block = block[:pos]

    HEADER_KEYWORDS = {'peak#', 'r.time', 'area%', 'similarity'}

    def _is_header(tokens):
        return len({t.lower() for t in tokens} & HEADER_KEYWORDS) >= 2

    def _parse_row(tokens):
        if len(tokens) < 6: return None
        try:
            area_pct   = float(tokens[3])
            similarity = int(tokens[4])
            name       = " ".join(tokens[5:]).strip()
        except: return None
        if area_pct <= 0 or area_pct > 100 or len(name) < 2: return None
        return area_pct, similarity, name

    compounds = []
    in_table  = False

    for line in block.splitlines():
        stripped = line.strip()
        if not stripped: continue
        if not in_table:
            if "Peak Report TIC" in stripped or "Peak#" in stripped:
                in_table = True
            continue
        tokens = stripped.split()
        if _is_header(tokens): continue
        try:
            int(tokens[0])
            parsed = _parse_row(tokens)
            if parsed:
                area_pct, similarity, name = parsed
                compounds.append({'name': name, 'area': area_pct,
                                  'nist_match': float(similarity)})
        except ValueError:
            if compounds and stripped and not stripped[0].isdigit():
                compounds[-1]['name'] = (compounds[-1]['name'] + " " + stripped).strip()

    compounds = [c for c in compounds if len(c['name']) >= 2 and 0 < c['area'] <= 100]

    if not compounds:
        raise ValueError("No compound rows found in Peak Report TIC table.")

    print(f"[PDF] Extracted {len(compounds)} compounds")
    return compounds

# ── RAG ────────────────────────────────────────────────────────────────────────
def get_rag_similar(plant_name: str, label: str, sel_cpds: list) -> list:
    try:
        q    = f"{plant_name} {label} {', '.join(sel_cpds[:5])}"
        qemb = EMBEDDER.encode([q])[0].tolist()
        res  = PLANT_COL.query(query_embeddings=[qemb], n_results=3)
        out  = []
        if res and res['documents'][0]:
            for doc, meta in zip(res['documents'][0], res['metadatas'][0]):
                out.append({
                    'plant_name':        meta.get('plant_name', '?'),
                    'label':             meta.get('label', '?'),
                    'evidence_strength': meta.get('evidence_strength', 'NONE'),
                    'summary':           doc[:220],
                })
        return out
    except Exception as e:
        print(f"  RAG error: {e}"); return []

# ── Core prediction ────────────────────────────────────────────────────────────
def predict_core(plant_name: str, compounds_raw: list, filter_nist: bool = True) -> dict:
    compounds, rem_tms, rem_area, rem_nist = quality_filter(compounds_raw, filter_nist)
    total = len(compounds)
    if total == 0: raise HTTPException(400, "No compounds remain after quality filtering.")
    if total < 3:  raise HTTPException(400, f"Only {total} compound(s) remain. Need ≥ 3.")

    raw_cpi = sel_area = sel_count = 0.0
    details  = []
    direct_cnt = inherited_cnt = cpi_only_cnt = 0

    print(f"\n{'='*50}")
    print(f"Scoring {total} compounds for: {plant_name}")
    print(f"{'='*50}")

    for c in compounds:
        name = c['name']
        area = c['area']
        wt   = abundance_weight(area)

        scores   = get_compound_scores(name)
        ev_score = int(scores['ev_score'])
        sel      = float(scores['selectivity'])
        stype    = scores['scoring_type']

        if stype == 'direct':      direct_cnt    += 1
        elif stype == 'inherited': inherited_cnt += 1
        else:                      cpi_only_cnt  += 1

        is_selective = sel > 0
        if is_selective:
            sel_count += 1
            sel_area  += area
            if ev_score > 0:
                raw_cpi += sel * area * wt * ev_score
        elif stype == 'cpi_only':
            # No Tanimoto match found — still fold in the abundance weight
            # as a small neutral nudge so the compound isn't invisible to CPI
            raw_cpi += wt 

        cpd_score = round(sel * area * wt, 6) if (is_selective and ev_score > 0) else 0.0

        details.append({
            'compound':         name,
            'area':             round(area, 3),
            'ev_score':         ev_score,
            'ev_label':         SCORE_LABELS.get(ev_score, '?'),
            'selectivity':      round(sel, 4),
            'mechanism':        scores.get('mechanism', ''),
            'source':           scores.get('source', ''),
            'scoring_type':     stype,
            'matched_compound': scores.get('matched_compound'),
            'tanimoto':         scores.get('tanimoto'),
            'is_selective':     is_selective,
            'is_novel':         scores.get('is_novel', False),
            'nist_match':       c.get('nist_match'),
            'compound_score':   cpd_score,
        })

    pct_sel = round(sel_count / total, 4) if total > 0 else 0.0

    if _FEAT_MAX > _FEAT_MIN:
        sel_cpi_norm = round((raw_cpi - _FEAT_MIN) / (_FEAT_MAX - _FEAT_MIN) * 10, 4)
    else:
        sel_cpi_norm = 0.0
    sel_cpi_norm = max(0.0, min(sel_cpi_norm, 10.0))

    print(f"\n  raw_cpi={raw_cpi:.4f} → sel_cpi_norm={sel_cpi_norm:.4f}")
    print(f"  sel_area={sel_area:.4f}  pct_sel={pct_sel:.4f}")

    X    = np.array([[sel_cpi_norm, sel_area, pct_sel]], dtype=np.float32)
    X_t  = torch.tensor(CNN_SCALER.transform(X), dtype=torch.float32)
    with torch.no_grad():
        logits = CNN_MODEL(X_t)
        proba  = torch.softmax(logits, dim=1)[0].numpy()
        pred   = int(logits.argmax(dim=1).item())
    label = "CARDIO" if pred == 1 else "NON-CARDIO"
    conf  = round(float(max(proba)) * 100, 1)
    print(f"  KNN → {label} ({conf}%)")

    sel_details = sorted([d for d in details if d['is_selective']],
                         key=lambda x: x['area'], reverse=True)
    ns_details  = sorted([d for d in details if not d['is_selective']],
                         key=lambda x: x['area'], reverse=True)
    rag_similar = get_rag_similar(plant_name, label,
                                  [d['compound'] for d in sel_details])

    # FIX-9: safe formatting — tanimoto may be None for fuzzy/no-SMILES cases
    flagged = []
    for d in details:
        if d['scoring_type'] != 'cpi_only': continue
        tan = d.get('tanimoto')
        if tan is not None:
            reason = f"Tanimoto={tan:.4f} < {TANIMOTO_THRESH}. Selectivity=0.0. Manual review needed."
        else:
            reason = "No SMILES found on PubChem. Selectivity=0.0. Manual review needed."
        flagged.append({
            'compound': d['compound'],
            'type':     d['scoring_type'],
            'tanimoto': tan,
            'matched':  d.get('matched_compound'),
            'reason':   reason,
        })

    novel_count = sum(1 for d in details if d['is_novel'])

    return {
        "plant_name": plant_name, "label": label, "confidence": conf,
        "quality_filter": {
            "total_input":       len(compounds_raw),
            "after_filter":      total,
            "tms_removed":       len(rem_tms),
            "area_removed":      len(rem_area),
            "nist_removed":      len(rem_nist),
            "nist_removed_list": rem_nist[:5],
            "area_removed_list": rem_area[:5],
        },
        "scoring_summary": {
            "direct_count":         direct_cnt,
            "inherited_count":      inherited_cnt,
            "novel_no_match_count": cpi_only_cnt,
            "novel_total":          novel_count,
            "novel_pct":            round(cpi_only_cnt / total * 100, 1) if total > 0 else 0,
            "reliability_warning": (
                "HIGH"     if cpi_only_cnt / total > 0.3  else
                "MODERATE" if cpi_only_cnt / total > 0.15 else
                "LOW"
            ),
        },
        "features": {
            "total_compounds": total,
            "selective_count": int(sel_count),
            "pct_selective":   round(pct_sel * 100, 1),
            "sel_area_pct":    round(sel_area, 2),
            "sel_cpi_norm":    sel_cpi_norm,
            "raw_cpi":         round(raw_cpi, 4),
        },
        "selective_compounds": sel_details,
        "non_selective_top5":  ns_details,
        "flagged_compounds":   flagged,
        "rag_similar_plants":  rag_similar,
        "reasoning": {
            "is_cardio":    label == "CARDIO",
            "sel_count":    int(sel_count), "total": total,
            "pct":          round(pct_sel * 100, 0),
            "sel_area":     round(sel_area, 1),
            "cpi":          sel_cpi_norm,
            "top_compound": sel_details[0]['compound'] if sel_details else None,
            "top_area":     sel_details[0]['area']     if sel_details else None,
        },
    }

# ── CSV parser ────────────────────────────────────────────────────────────────
def parse_csv_text(text: str) -> list:
    df = None
    for sep in [';', ',', '\t']:
        try:
            test = pd.read_csv(io.StringIO(text), sep=sep)
            if len(test.columns) >= 2: df = test; break
        except: pass
    if df is None:
        rows = []
        for line in text.strip().splitlines():
            line = line.strip()
            if not line: continue
            idx = max(line.rfind(','), line.rfind(';'))
            if idx == -1: continue
            try:
                rows.append({'compound_name': line[:idx].strip().strip('"\''),
                             'area_percent': float(line[idx+1:].strip().replace('%', ''))})
            except: continue
        if rows: df = pd.DataFrame(rows)
    if df is None or len(df) == 0: raise ValueError("Cannot parse CSV.")

    comp_col = area_col = nist_col = None
    for col in df.columns:
        if any(kw in str(col).lower() for kw in ['nist','match','quality','similarity']):
            nist_col = col; break
    for col in df.columns:
        if col == nist_col: continue
        cd = df[col].dropna().astype(str)
        nc = sum(1 for v in cd if v.replace('.','').replace('-','').replace('%','').strip().isdigit())
        if len(cd) - nc > len(cd) * 0.5: comp_col = col; break
    if not comp_col:
        for col in df.columns:
            if col != nist_col: comp_col = col; break
    for col in df.columns:
        if col in (nist_col, comp_col): continue
        if len(pd.to_numeric(df[col], errors='coerce').dropna()) > 0: area_col = col; break
    if not comp_col or not area_col: raise ValueError("Cannot detect compound/area columns")

    raw = []
    for _, row in df.iterrows():
        name = str(row[comp_col] or '').strip()
        try: area = float(str(row[area_col]).replace('%', '').strip())
        except: continue
        if not name or name == 'nan' or not (0 < area <= 100): continue
        entry = {'name': name, 'area': area}
        if nist_col:
            try: entry['nist_match'] = float(str(row[nist_col]).replace('%', '').strip())
            except: pass
        raw.append(entry)
    return raw

# ── Health ────────────────────────────────────────────────────────────────────
def check_ollama():
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=3)
        if r.status_code == 200:
            models = [m['name'] for m in r.json().get('models', [])]
            if any(OLLAMA_MODEL.split(':')[0] in m for m in models):
                return True, f"Ollama ready · {OLLAMA_MODEL}"
            return False, f"Model '{OLLAMA_MODEL}' not loaded"
    except: pass
    return False, "Ollama not running"

# ── Endpoints ──────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    ok, msg = check_ollama()
    return {
        "status": "ok", "version": "7.3", "ollama": msg, "ollama_ok": ok,
        "evidence_size":     len(EVIDENCE_DB),
        "selectivity_size":  len(SELECTIVITY),
        "smiles_cache_size": len(_SMILES_CACHE),
        "smiles_cache_ready": _CACHE_READY.is_set(),
        "feat_min": _FEAT_MIN, "feat_max": _FEAT_MAX,
        "cpi_separation": {
            "cardio_avg":    round(c_avg, 4),
            "noncardio_avg": round(nc_avg, 4),
            "diff":          round(c_avg - nc_avg, 4),
            "status": "good" if c_avg - nc_avg >= 1.0 else "WARNING",
        },
        "config": {
            "area_threshold":  AREA_THRESHOLD,
            "nist_threshold":  NIST_THRESHOLD,
            "tanimoto_thresh": TANIMOTO_THRESH,
        },
    }

@app.post("/predict")
def predict(req: PredictRequest):
    if not req.compounds: raise HTTPException(400, "No compounds provided")
    if len(req.compounds) < 3: raise HTTPException(400, "Provide at least 3 compounds")
    raw = [{"name": c.name, "area": c.area, "nist_match": c.nist_match}
           for c in req.compounds]
    return predict_core(req.plant_name, raw)

@app.post("/predict-csv")
async def predict_csv(plant_name: str = Form(...), file: UploadFile = File(...)):
    content = await file.read()
    try: text = content.decode('utf-8')
    except: text = content.decode('latin-1')
    try: raw = parse_csv_text(text)
    except ValueError as e: raise HTTPException(400, str(e))
    if not raw: raise HTTPException(400, "No valid compounds found in CSV")
    return predict_core(plant_name, raw)

@app.post("/predict-pdf")
async def predict_pdf(plant_name: str = Form(...), file: UploadFile = File(...)):
    content = await file.read()
    if not content: raise HTTPException(400, "Empty file")
    try: raw = extract_pdf_compounds(content)
    except ValueError as e: raise HTTPException(400, str(e))
    if not raw: raise HTTPException(400, "No valid compounds extracted from PDF")
    print(f"PDF extracted {len(raw)} compounds from '{file.filename}'")
    return predict_core(plant_name, raw, filter_nist=False)