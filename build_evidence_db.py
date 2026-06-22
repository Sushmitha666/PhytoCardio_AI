import os
import json
import time
import requests

# ── CONFIG ──────────────────────────────────────────────────────────────────
DATABASES_DIR = r"C:\Users\sushm\OneDrive\Desktop\cpi_project\data\databases"
EVIDENCE_DIR  = r"C:\Users\sushm\OneDrive\Desktop\evidence_db"
OUTPUT_FILE   = os.path.join(EVIDENCE_DIR, "compound_evidence_db.json")
FINAL_FILE    = os.path.join(EVIDENCE_DIR, "compound_evidence_final.json")

PUBCHEM_BASE  = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
PUBMED_BASE   = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
DELAY         = 1.0
# ────────────────────────────────────────────────────────────────────────────

os.makedirs(EVIDENCE_DIR, exist_ok=True)

KNOWN_SCORES = {
    "ethanol":          {"score": -1, "evidence_level": "Toxic",      "reason": "Known solvent, toxic at high doses, not a bioactive phytochemical."},
    "trichloromethane": {"score": -1, "evidence_level": "Toxic",      "reason": "Chloroform — known toxic solvent."},
    "hexane":           {"score": -1, "evidence_level": "Toxic",      "reason": "Known toxic solvent, not a bioactive compound."},
    "methanol":         {"score": -1, "evidence_level": "Toxic",      "reason": "Known toxic solvent."},
    "acetone":          {"score":  0, "evidence_level": "Not tested", "reason": "Common solvent, no therapeutic bioactivity."},
}


# ── STEP 1: Collect unique compounds ────────────────────────────────────────
def collect_unique_compounds() -> list:
    all_compounds = set()
    for db_file in ["cardio_db.json", "noncardio_db.json"]:
        path = os.path.join(DATABASES_DIR, db_file)
        if not os.path.exists(path):
            print(f"⚠️  {db_file} not found, skipping.")
            continue
        with open(path, "r", encoding="utf-8") as f:
            db = json.load(f)
        for plant, compounds in db.items():
            for entry in compounds:
                name = entry.get("compound_name", "").strip().rstrip("-").strip()
                if name:
                    all_compounds.add(name)
    return sorted(all_compounds)


# ── STEP 2: PubChem ──────────────────────────────────────────────────────────
def get_pubchem_cid(compound_name: str):
    try:
        url = f"{PUBCHEM_BASE}/compound/name/{requests.utils.quote(compound_name)}/property/IUPACName/JSON"
        r = requests.get(url, timeout=10)
        time.sleep(DELAY)
        if r.status_code == 200:
            data = r.json()
            cid = data["PropertyTable"]["Properties"][0]["CID"]
            return str(cid)
    except Exception:
        pass
    return None


def check_pubchem_toxicity(cid: str) -> bool:
    try:
        url2 = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/{cid}/JSON?heading=GHS+Classification"
        r = requests.get(url2, timeout=10)
        time.sleep(DELAY)
        if r.status_code == 200:
            text = r.text.lower()
            toxic_keywords = ["fatal if swallowed", "fatal if inhaled",
                              "toxic if swallowed", "toxic if inhaled",
                              "lethal", "acute toxicity"]
            if any(kw in text for kw in toxic_keywords):
                return True
    except Exception:
        pass
    return False


# ── STEP 3: PubMed ───────────────────────────────────────────────────────────
def pubmed_search_count(compound_name: str, extra_term: str) -> int:
    try:
        query = f'"{compound_name}"[Title/Abstract] AND ({extra_term})'
        params = {
            "db":      "pubmed",
            "term":    query,
            "retmax":  0,
            "retmode": "json"
        }
        r = requests.get(f"{PUBMED_BASE}/esearch.fcgi", params=params, timeout=10)
        time.sleep(DELAY)
        if r.status_code == 200:
            return int(r.json()["esearchresult"]["count"])
    except Exception:
        pass
    return 0


# ── STEP 4: Evidence score ───────────────────────────────────────────────────
def get_evidence_score(compound_name: str, cid) -> dict:
    try:
        # Check known solvents first
        normalized = compound_name.lower().strip()
        if normalized in KNOWN_SCORES:
            result = KNOWN_SCORES[normalized].copy()
            result["status"] = "ok"
            return result

        # Check toxicity via PubChem
        if cid and check_pubchem_toxicity(cid):
            human_count = pubmed_search_count(
                compound_name,
                "clinical trial OR human subjects OR randomized controlled"
            )
            if human_count >= 3:
                return {
                    "score":          3,
                    "evidence_level": "Human",
                    "reason":         f"Human clinical studies found ({human_count} articles); toxic properties also noted.",
                    "status":         "ok"
                }
            return {
                "score":          -1,
                "evidence_level": "Toxic",
                "reason":         "Flagged as toxic in PubChem GHS classification.",
                "status":         "ok"
            }

        # Check human studies
        human_count = pubmed_search_count(
            compound_name,
            "clinical trial OR human subjects OR randomized controlled OR human study"
        )
        if human_count >= 3:
            return {
                "score":          3,
                "evidence_level": "Human",
                "reason":         f"Human clinical studies found on PubMed ({human_count} articles).",
                "status":         "ok"
            }

        # Check animal studies
        animal_count = pubmed_search_count(
            compound_name,
            "animal study OR rat OR mouse OR mice OR in vivo OR rodent"
        )
        if animal_count >= 3:
            return {
                "score":          2,
                "evidence_level": "Animal",
                "reason":         f"Animal/in vivo studies found on PubMed ({animal_count} articles).",
                "status":         "ok"
            }

        # Check cell culture studies
        cell_count = pubmed_search_count(
            compound_name,
            "cell culture OR in vitro OR cell line OR cytotoxicity"
        )
        if cell_count >= 2:
            return {
                "score":          1,
                "evidence_level": "Cell culture",
                "reason":         f"In vitro/cell culture studies found on PubMed ({cell_count} articles).",
                "status":         "ok"
            }

        # Genuinely nothing found
        return {
            "score":          0,
            "evidence_level": "Not tested",
            "reason":         "No studies found on PubMed or PubChem for this compound.",
            "status":         "ok"
        }

    except Exception as e:
        print(f"  ❌ Exception during scoring: {e}")
        return {
            "score":          0,
            "evidence_level": "Not tested",
            "reason":         f"Scoring failed due to error: {str(e)}",
            "status":         "failed"
        }


# ── STEP 5: Safe save ────────────────────────────────────────────────────────
def save_db(db: dict):
    tmp = OUTPUT_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=2, ensure_ascii=False)
        os.replace(tmp, OUTPUT_FILE)
    except PermissionError:
        try:
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(db, f, indent=2, ensure_ascii=False)
        except PermissionError:
            print("  ⚠️  Could not save — file is locked. Will retry next compound.")


def load_existing_db() -> dict:
    if os.path.exists(OUTPUT_FILE):
        try:
            with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, ValueError):
            print("⚠️  Existing DB corrupted or empty — starting fresh.")
    return {}


# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    print("Collecting unique compounds from both databases...")
    compounds = collect_unique_compounds()
    print(f"Total unique compounds found: {len(compounds)}\n")

    evidence_db = load_existing_db()
    already_done = len(evidence_db)

    if already_done:
        print(f"Resuming — {already_done} compounds already scored, skipping those.\n")

    for idx, compound in enumerate(compounds, start=1):
        # Skip already scored compounds UNLESS they previously failed
        if compound in evidence_db:
            if evidence_db[compound].get("status") != "failed":
                continue
            print(f"[{idx}/{len(compounds)}] Rescoring previously failed: {compound}")
        else:
            print(f"[{idx}/{len(compounds)}] Scoring: {compound}")

        cid = get_pubchem_cid(compound)
        if cid:
            print(f"  PubChem CID: {cid}")
        else:
            print(f"  PubChem: not found — using PubMed only")

        result = get_evidence_score(compound, cid)

        evidence_db[compound] = {
            "s_no":           idx,
            "compound_name":  compound,
            "pubchem_cid":    cid if cid else "Not found",
            "evidence_score": result["score"],
            "evidence_level": result["evidence_level"],
            "reason":         result["reason"],
            "status":         result["status"]
        }

        print(f"  → Score: {result['score']} ({result['evidence_level']}) | {result['reason']} | status: {result['status']}")

        save_db(evidence_db)
        time.sleep(2)

    # ── Final clean list ─────────────────────────────────────────────────────
    final_list = []
    for i, (compound, data) in enumerate(evidence_db.items(), start=1):
        final_list.append({
            "s_no":           i,
            "compound_name":  compound,
            "pubchem_cid":    data.get("pubchem_cid", "Not found"),
            "evidence_score": data["evidence_score"],
            "evidence_level": data["evidence_level"],
            "reason":         data["reason"],
            "status":         data.get("status", "unknown")
        })

    with open(FINAL_FILE, "w", encoding="utf-8") as f:
        json.dump(final_list, f, indent=2, ensure_ascii=False)

    # ── Summary ──────────────────────────────────────────────────────────────
    failed  = sum(1 for d in evidence_db.values() if d.get("status") == "failed")
    success = len(evidence_db) - failed

    print(f"\n✅ Done!")
    print(f"   Working DB   → {OUTPUT_FILE}")
    print(f"   Final list   → {FINAL_FILE}")
    print(f"   Total scored : {len(final_list)} compounds")
    print(f"   Successful   : {success}")
    print(f"   Failed       : {failed} (rerun script to retry these)")


if __name__ == "__main__":
    main()