"""
Phase 1a: Cancer term inventory from Mondo Disease Ontology.

Extracts all neoplasm/cancer terms from Mondo, with:
- Term ID, label, definition
- Synonyms (exact, broad, narrow, related)
- Cross-references (NCIt, OMIM, ORDO, MeSH, DOID, ICD10CM, SCTID)
- Anatomical location (disease_has_location → UBERON/CL IDs)
- Germline gene basis (has_material_basis_in_germline_mutation_in)
- Molecular/structural basis relationships
- Mondo subsets (flags histopathological subtypes, disease groupings, etc.)
- Immediate parent terms
- Subclass depth from neoplasm root (BFS, iterative)

Mondo does not use explicit taxon constraints (RO:0002161/RO:0002162) on
cancer terms — most terms are universally scoped. Species specificity is
inferred from xrefs and literature (addressed in Phase 3).

Outputs:
  curation/mondo_cancer_terms.tsv      -- full term table
  ontology/term_gap_requests.tsv       -- stub for gap tracking
"""

import csv
import sys
from collections import deque
from pathlib import Path

import pronto

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

NEOPLASM_ROOT = "MONDO:0005070"  # "neoplasm"

XREF_PREFIXES = {"NCIT", "OMIM", "ORDO", "MESH", "DOID", "ICD10CM", "ICD9", "SCTID"}

MONDO_OBO_URL = (
    "https://github.com/monarch-initiative/mondo/releases/latest/download/mondo.obo"
)

# Relationship IDs to extract (OBO short IDs)
REL_LOCATION = "disease_has_location"
REL_GERMLINE = "has_material_basis_in_germline_mutation_in"
REL_BASIS_DISRUPTION = "disease_has_basis_in_disruption_of"
REL_BASIS_DYSFUNCTION = "disease_has_basis_in_dysfunction_of"

ROOT_DIR = Path(__file__).resolve().parents[1]
CURATION_DIR = ROOT_DIR / "curation"
ONTOLOGY_DIR = ROOT_DIR / "ontology"
OUTPUT_TERMS = CURATION_DIR / "mondo_cancer_terms.tsv"
OUTPUT_GAPS = ONTOLOGY_DIR / "term_gap_requests.tsv"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_synonyms(term: pronto.Term) -> dict:
    out: dict = {"exact": [], "broad": [], "narrow": [], "related": []}
    for syn in term.synonyms:
        scope = syn.scope.lower() if syn.scope else "related"
        if scope in out:
            out[scope].append(syn.description)
        else:
            out["related"].append(syn.description)
    return out


def get_xrefs(term: pronto.Term, prefixes: set) -> dict:
    out: dict = {}
    for xref in term.xrefs:
        prefix = xref.id.split(":")[0].upper() if ":" in xref.id else "OTHER"
        if prefix in prefixes:
            out.setdefault(prefix, []).append(xref.id)
    return out


def get_relationships(term: pronto.Term) -> dict:
    """
    Extract selected relationships from a term.
    Returns dict keyed by relationship short ID.
    """
    out: dict = {
        REL_LOCATION: [],
        REL_GERMLINE: [],
        REL_BASIS_DISRUPTION: [],
        REL_BASIS_DYSFUNCTION: [],
    }
    for rel, targets in term.relationships.items():
        rel_id = rel.id  # e.g. "disease_has_location" or full CURIE
        # Match by short label or by CURIE suffix
        for key in out:
            if key in rel_id or rel_id.endswith(key):
                for target in targets:
                    out[key].append(target.id)
    return out


def get_parents(term: pronto.Term) -> list:
    return [p.id for p in term.superclasses(distance=1, with_self=False)]


def bfs_depths(root: pronto.Term) -> dict:
    """
    BFS from root through is_a (superclass) hierarchy to compute depth
    of all descendants. Avoids Python recursion limits.
    Returns dict: term_id -> depth.
    """
    depths: dict = {root.id: 0}
    queue: deque = deque([root])
    while queue:
        parent = queue.popleft()
        parent_depth = depths[parent.id]
        for child in parent.subclasses(distance=1, with_self=False):
            if child.id not in depths:
                depths[child.id] = parent_depth + 1
                queue.append(child)
    return depths


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    print("Loading Mondo OBO (this may take a minute)...", flush=True)

    local_cache = ONTOLOGY_DIR / "mondo.obo"
    if local_cache.exists():
        print(f"  Using cached file: {local_cache}", flush=True)
    else:
        print(f"  Downloading from {MONDO_OBO_URL}", flush=True)
        import urllib.request
        ONTOLOGY_DIR.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MONDO_OBO_URL, local_cache)
        print(f"  Saved to {local_cache}", flush=True)

    onto = pronto.Ontology(str(local_cache))
    print(f"Ontology loaded: {len(onto)} terms", flush=True)

    if NEOPLASM_ROOT not in onto:
        sys.exit(f"Error: root term {NEOPLASM_ROOT} not found in ontology.")

    root = onto[NEOPLASM_ROOT]
    print(f"Root term: {root.id} '{root.name}'", flush=True)

    print("Collecting all cancer/neoplasm descendants...", flush=True)
    cancer_terms = list(root.subclasses(with_self=True))
    print(f"  Found {len(cancer_terms)} terms under {NEOPLASM_ROOT}", flush=True)

    print("Computing BFS depths...", flush=True)
    depth_map = bfs_depths(root)

    fieldnames = [
        "mondo_id",
        "label",
        "definition",
        "depth_from_neoplasm_root",
        "parent_ids",
        "subsets",
        "synonyms_exact",
        "synonyms_broad",
        "synonyms_narrow",
        "synonyms_related",
        "xref_ncit",
        "xref_omim",
        "xref_ordo",
        "xref_mesh",
        "xref_doid",
        "xref_icd10cm",
        "xref_sctid",
        "anatomical_location_uberon",
        "germline_gene_basis",
        "basis_in_disruption_of",
        "basis_in_dysfunction_of",
        "is_obsolete",
    ]

    CURATION_DIR.mkdir(parents=True, exist_ok=True)
    rows_written = 0
    with open(OUTPUT_TERMS, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for term in cancer_terms:
            syns = get_synonyms(term)
            xrefs = get_xrefs(term, XREF_PREFIXES)
            rels = get_relationships(term)
            parents = get_parents(term)
            depth = depth_map.get(term.id, -1)
            defn = str(term.definition).strip() if term.definition else ""
            subsets = "|".join(sorted(term.subsets))

            row = {
                "mondo_id": term.id,
                "label": term.name or "",
                "definition": defn,
                "depth_from_neoplasm_root": depth,
                "parent_ids": "|".join(parents),
                "subsets": subsets,
                "synonyms_exact": "|".join(syns["exact"]),
                "synonyms_broad": "|".join(syns["broad"]),
                "synonyms_narrow": "|".join(syns["narrow"]),
                "synonyms_related": "|".join(syns["related"]),
                "xref_ncit": "|".join(xrefs.get("NCIT", [])),
                "xref_omim": "|".join(xrefs.get("OMIM", [])),
                "xref_ordo": "|".join(xrefs.get("ORDO", [])),
                "xref_mesh": "|".join(xrefs.get("MESH", [])),
                "xref_doid": "|".join(xrefs.get("DOID", [])),
                "xref_icd10cm": "|".join(xrefs.get("ICD10CM", [])),
                "xref_sctid": "|".join(xrefs.get("SCTID", [])),
                "anatomical_location_uberon": "|".join(rels[REL_LOCATION]),
                "germline_gene_basis": "|".join(rels[REL_GERMLINE]),
                "basis_in_disruption_of": "|".join(rels[REL_BASIS_DISRUPTION]),
                "basis_in_dysfunction_of": "|".join(rels[REL_BASIS_DYSFUNCTION]),
                "is_obsolete": str(term.obsolete),
            }
            writer.writerow(row)
            rows_written += 1

    print(f"Wrote {rows_written} terms to {OUTPUT_TERMS}", flush=True)

    # Summary statistics
    import pandas as pd
    df = pd.read_csv(OUTPUT_TERMS, sep="\t", dtype=str)
    active = df[df["is_obsolete"] == "False"]
    has_ncit = active["xref_ncit"].notna() & (active["xref_ncit"] != "")
    has_location = active["anatomical_location_uberon"].notna() & (active["anatomical_location_uberon"] != "")
    histo_subtype = active["subsets"].str.contains("ordo_histopathological_subtype", na=False)
    disease_grouping = active["subsets"].str.contains("disease_grouping", na=False)
    print("\n--- Summary ---")
    print(f"  Total terms (incl. obsolete): {len(df)}")
    print(f"  Active terms:                 {len(active)}")
    print(f"  With NCIt xref:               {has_ncit.sum()}")
    print(f"  With anatomical location:     {has_location.sum()}")
    print(f"  Histopathological subtypes:   {histo_subtype.sum()}")
    print(f"  Disease groupings:            {disease_grouping.sum()}")
    print(f"  Max depth from neoplasm root: {active['depth_from_neoplasm_root'].astype(int).max()}")

    # Write gap tracking stub
    gap_fieldnames = [
        "proposed_label",
        "proposed_mondo_id",
        "species_ncbi_taxon_id",
        "species_common_name",
        "parent_mondo_id",
        "definition",
        "evidence_pmids",
        "xref_ncit",
        "xref_vetcancer",
        "gap_type",          # missing_term | too_coarse | wrong_scope
        "mondo_issue_url",
        "status",            # pending | submitted | accepted | rejected
        "notes",
    ]
    if not OUTPUT_GAPS.exists():
        ONTOLOGY_DIR.mkdir(parents=True, exist_ok=True)
        with open(OUTPUT_GAPS, "w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=gap_fieldnames, delimiter="\t")
            writer.writeheader()
        print(f"\nCreated gap tracking stub: {OUTPUT_GAPS}", flush=True)

    print("\nPhase 1a complete.", flush=True)


if __name__ == "__main__":
    main()
