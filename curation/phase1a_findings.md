# Phase 1a Findings: Mondo Cancer Term Inventory

Mondo OBO version downloaded: latest release (cached at `ontology/mondo.obo`)
Full term table: `curation/mondo_cancer_terms.tsv`

## Summary statistics

| Metric | Count |
|---|---|
| Total cancer/neoplasm terms (under MONDO:0005070) | 4,372 |
| With NCIt cross-reference | 3,705 (85%) |
| With anatomical location (disease_has_location → UBERON/CL) | 327 (7%) |
| Flagged as ORDO histopathological subtype | 36 |
| Flagged as disease grouping | 119 |
| Max hierarchy depth from neoplasm root | 9 |

Depth distribution (most specific subtypes are at depth 5–9):
- Depth 1–2: 49 broad grouping terms
- Depth 3–4: 1,248 mid-level cancer types
- Depth 5–6: 1,436 specific cancer subtypes
- Depth 7–9: 158 highly specific molecular/genetic subtypes

## Taxon constraints
Mondo does **not** use explicit taxon constraint properties (RO:0002161/RO:0002162) on cancer terms.
Most terms are universally scoped by design. Species specificity is handled by:
- Term labels (e.g., "childhood" or "pediatric" for age)
- Cross-references to species-specific resources
- In our KG: `in_taxon` triples on disease-to-species edges (not Mondo-level)

## Key terms confirmed present

| Cancer type | Mondo ID | Depth | Notes |
|---|---|---|---|
| Osteosarcoma (general) | MONDO:0009807 | 3 | Well-covered; 23 osteosarcoma terms total |
| Conventional osteosarcoma | MONDO:0002631 | 5 | Closest to canine/human comparison target |
| Chondroblastic osteosarcoma | MONDO:0002627 | 6 | |
| Osteoblastic osteosarcoma | MONDO:0020660 | 6 | |
| Angiosarcoma | MONDO:0016982 | 4 | General term; spleen/heart site terms at depth 5 |
| Spleen angiosarcoma | MONDO:0002376 | 4 | Closest to canine hemangiosarcoma location |
| Histiocytic sarcoma | MONDO:0019479 | 4 | Only 1 term; no canine subtype terms |
| DLBCL (general) | MONDO:0018905 | 6 | 25 DLBCL terms total; GCB/ABC subtypes present |
| DLBCL GCB type | MONDO:0850419 | 7 | Relevant for canine DLBCL comparison |
| DLBCL ABC type | MONDO:0850418 | 7 | Relevant for canine DLBCL comparison |
| Mast cell neoplasm | MONDO:0002724 | 4 | Human-focused; canine MCT grading absent |
| T-cell lymphoma, PTCL-NOS | MONDO:0004964 | 7 | |
| ALCL, ALK+ | MONDO:0017602 | 8 | |
| ALCL, ALK- | MONDO:0017603 | 8 | |
| Rhabdomyosarcoma | MONDO:0005212 | 4 | 40 terms; alveolar/embryonal subtypes present |
| Melanoma | MONDO:0005105 | 2 | 69 terms; well-covered |
| Mesothelioma | MONDO:0005065 | 2 | 25 terms; well-covered |

## Critical gaps identified (seed for `ontology/term_gap_requests.tsv`)

| Missing cancer | Species relevance | Closest existing Mondo term | Gap type |
|---|---|---|---|
| Hemangiosarcoma | Dog, cat, cattle | MONDO:0016982 (angiosarcoma) | missing_term — preferred label in veterinary medicine differs; also may be biologically distinct |
| Canine transmissible venereal tumor (CTVT) | Dog only | None | missing_term — unique transmissible allograft tumor |
| Tasmanian devil facial tumor disease 1 (DFTD1) | Tasmanian devil | None | missing_term — unique transmissible allograft tumor |
| Tasmanian devil facial tumor disease 2 (DFTD2) | Tasmanian devil | None | missing_term — second independent transmissible tumor lineage |
| Feline injection-site sarcoma (FISS) | Cat | MONDO:0005070 subtypes (soft tissue sarcoma) | missing_term — defined by aetiology (vaccination/injection site), not histology alone |
| Marek's disease-associated T-cell lymphoma | Chicken | MONDO:0004964 (PTCL-NOS) | missing_term — herpesvirus-driven; distinct biology |
| Avian leukosis virus-associated lymphoma | Chicken | MONDO:0005062 (lymphoma) | missing_term |
| Bovine leukemia virus-associated lymphoma | Cattle | MONDO:0005062 (lymphoma) | missing_term — enzootic bovine leukosis |
| Canine mast cell tumor grade I | Dog | MONDO:0002724 (mast cell neoplasm) | too_coarse — Patnaik/Kiupel grading not represented |
| Canine mast cell tumor grade II | Dog | MONDO:0002724 | too_coarse |
| Canine mast cell tumor grade III | Dog | MONDO:0002724 | too_coarse |
| Canine localized histiocytic sarcoma | Dog | MONDO:0019479 (histiocytic sarcoma) | too_coarse |
| Canine disseminated histiocytic sarcoma | Dog | MONDO:0019479 | too_coarse |
| Feline alimentary lymphoma (low-grade) | Cat | MONDO:0005062 | too_coarse — biologically distinct from human GI lymphomas |

## Notes for schema design (feeding Phase 1c)

1. The `disease_has_location` → UBERON/CL linkages in Mondo (327 terms) are directly usable as anatomical anchor points but are incomplete. Many terms encode location only in their label string.
2. The `has_material_basis_in_germline_mutation_in` relationship is populated for hereditary cancer syndromes — relevant for germline predisposition comparisons across species but not for somatic subtypes.
3. The `ordo_histopathological_subtype` subset (36 terms) explicitly marks terms representing morphological/molecular subtypes — these are high-priority targets for cross-species comparison.
4. The `disease_grouping` subset (119 terms) flags terms that are groupings of multiple diseases — these should generally be excluded from subtype-level comparison edges in the KG.
5. Terms at depth ≥ 5 without an NCIt cross-reference (667 terms) may represent gaps in cross-resource harmonization and warrant additional review.
