# Cross-Species Cancer Comparison: Workplan

**Goal:** Build a knowledge graph extension onto the Monarch KG representing molecularly-grounded equivalences between cancer subtypes across all vertebrate species — not based on tissue of origin alone, but on shared driver genes, pathway activation patterns, molecular subtypes, and mutational signatures.

**Approach:** Literature and database synthesis only. No new data generation.

**Output:** KGX-formatted node/edge files for ingestion into Monarch KG, plus SSSOM mapping files for cross-species disease equivalences, and new Mondo term requests for missing veterinary cancer subtypes.

---

## Early Decisions Required (resolve before Phase 2)

These decisions have downstream consequences for schema and curation and should be settled first:

1. **Induced vs. spontaneous tumors**: Include data from transgenic/chemically-induced animal models (especially zebrafish, mouse), or restrict to spontaneous tumors only? Spontaneous is cleaner biologically; induced models offer more molecular data.
2. **Virally-driven cancers**: Include virally-induced cancers (Marek's disease T-cell lymphoma, bovine leukemia virus lymphoma, etc.)? They have distinct molecular features but are biologically relevant comparators to human viral-associated cancers (EBV+ DLBCL, HPV+ SCC).
3. **Biolink predicate strategy**: ~~Does `biolink:similar_to` suffice, or should a new predicate be proposed?~~ **RESOLVED (Phase 1c):** Use `biolink:similar_to` for Disease→Disease edges; `biolink:contributes_to` (Gene→Disease direction) for driver gene edges; `biolink:related_to` interim for Disease→Pathway pending Biolink proposal. See `schema/kg_schema_design.md`.
4. **Evidence floor for subtype-level inclusion**: Suggested minimum: ≥2 independent studies reporting molecular features AND ≥10 total cases. Below this threshold, include at the broader cancer category level and flag for future upgrade.
5. **Similarity metric**: ~~Decide whether to use a continuous score, tiered confidence, or SSSOM predicates.~~ **RESOLVED (Phase 1c):** Use continuous composite score (0–1) on KG edges + SSSOM predicates keyed to tiers: ≥0.70 → `skos:exactMatch`, 0.40–0.69 → `skos:closeMatch`, 0.20–0.39 → `skos:relatedMatch`. See `schema/kg_schema_design.md`.

---

## Phase 1: Ontology Audit and Schema Design (Weeks 1–4)

### 1a. Cancer term inventory
- Pull all cancer/neoplasm terms from Mondo that have cross-species scope (use `in_taxon` and `has_manifestation` relations)
- Cross-reference with: NCIt (NCI Thesaurus), SNOMED Veterinary extension, VetCancer thesaurus literature
- Identify gaps: veterinary-specific subtypes not yet in Mondo
- Flag terms that exist in Mondo at a coarser granularity than the molecular subtype literature supports
- **Output:** Spreadsheet: cancer_type × species × Mondo_ID × gap_flag

### 1b. Feature vocabulary selection
Establish controlled vocabularies for each comparison axis:

| Feature | Vocabulary | Source |
|---|---|---|
| Driver genes | HGNC symbols + ortholog PANTHER IDs | HGNC, PANTHER |
| Pathways | Reactome pathway IDs | Reactome |
| Molecular subtypes | Literature-defined labels (e.g., PAM50, GCB/ABC) | TCGA, literature |
| Mutational signatures | COSMIC SBS/DBS/ID signature IDs | COSMIC v3.4+ |
| Alteration types | SO terms (missense_variant, copy_number_gain, etc.) | Sequence Ontology |

- **Output:** Controlled vocabulary reference document for curators

### 1c. KG schema design
- Review Biolink Model v3+ for existing predicates:
  - `biolink:similar_to` — may suffice for disease-disease edges
  - `biolink:has_biomarker` — may apply for driver gene associations
  - `biolink:DiseaseToDiseaseAssociation` — existing association type
- Design new predicates if needed; draft as LinkML extension
- Define KGX schema for new node and edge types:
  - Node types: Disease (Mondo), Gene (species-specific ID), Pathway (Reactome), MolecularSubtype (new)
  - Edge types: disease-to-disease similarity, disease-to-gene (driver), disease-to-pathway
- Define evidence/provenance model: ECO codes + PMID lists on each edge
- Design SSSOM file structure for cross-species disease equivalence mappings
- **Output:** Schema design document; draft LinkML extension file; example KGX node/edge TSV templates

### 1d. Mondo term gap remediation (start early, runs throughout project)
- File GitHub issues on the Mondo repository for missing veterinary cancer subtypes identified in 1a
- Engage Mondo editors; this process takes weeks to months
- Maintain a local interim ID scheme (e.g., `LOCAL:vet_cancer_001`) for terms pending Mondo acceptance

### 1e. Biolink/infores actions (complete before Phase 2)
These were identified in Phase 1c and must be initiated early as they block downstream KG authoring:
1. **Register `infores:cancer-genes-lifewide`** — file PR to `biolink/information-resource-registry`; required as `primary_knowledge_source` on all new edges. File first.
2. **Propose `biolink:DiseaseToPathwayAssociation`** — file GitHub issue on `biolink/biolink-model`; needed to properly type Disease→Pathway edges (currently using `biolink:related_to` as interim). Include this project as a motivating use case.
3. **Propose `alteration_type` qualifier on `GeneToDiseaseAssociation`** — file after Proposal 2; lower priority, interim workaround is comment columns.
- Draft text for all three is in `schema/biolink_extension_proposals.md`

---

## Phase 2: Human Cancer Reference Profiles (Weeks 3–8)

Build structured molecular feature profiles for ~50 well-characterized human cancer subtypes. These serve as the reference anchor for cross-species comparisons.

### Sources
- **COSMIC Cancer Gene Census (CGC):** driver gene annotations, alteration types, cancer type scope
- **TCGA / cBioPortal:** pathway activation frequencies, molecular subtype prevalence, mutation frequencies
- **COSMIC mutational signatures:** dominant SBS/DBS/ID signatures per TCGA cohort
- **Reactome:** pathway annotations for driver genes
- **OncoTree:** subtype hierarchy for scope resolution

### Data to capture per subtype
- Mondo ID and NCIt ID
- Curated driver gene list: gene symbol, ortholog PANTHER ID, alteration type (SO term), role (oncogene/TSG)
- Activated pathways: Reactome IDs with evidence PMIDs
- Molecular subtype labels (if defined, e.g., BRCA PAM50, DLBCL GCB/ABC)
- Dominant mutational signatures (top 2–3 by contribution)

### Prioritized subtypes (starting set)
Focus first on cancer types with known animal counterparts:
- Osteosarcoma, diffuse large B-cell lymphoma (GCB and ABC), T-cell lymphoma subtypes (PTCL-NOS, ALCL), hemangiosarcoma/angiosarcoma, mast cell tumor/GIST, mammary carcinoma subtypes, oral SCC, transitional cell carcinoma, hepatocellular carcinoma, melanoma, rhabdomyosarcoma, meningioma, thyroid carcinoma

### Output
- Structured TSV: `human_cancer_profiles.tsv`
- KGX-ready node and edge files for human reference set

---

## Phase 3: Systematic Cross-Species Literature Mining (Weeks 6–18)

For each species tier, extract the same structured data as Phase 2. Record all evidence with PMIDs.

### Species tiers by data richness

**Tier 1 — Expect subtype-level data**

| Species | Key cancer types with molecular data | Primary sources |
|---|---|---|
| Dog (*Canis lupus familiaris*) | Osteosarcoma, DLBCL, T-cell lymphoma, hemangiosarcoma, mast cell tumor (grade I/II/III), mammary carcinoma, oral melanoma, TCC/UC, histiocytic sarcoma | CCOGC, NCI COTC, Tonomura et al., Dickerson et al., Decker et al., Thomas et al., Hedan et al. |
| Zebrafish (*Danio rerio*) | T-ALL, rhabdomyosarcoma, melanoma, HCC, MPNST | ZFIN, Langenau et al., Lam et al., Patton & Zon reviews |

**Tier 2 — Expect some subtype-level data**

| Species | Key cancer types | Notes |
|---|---|---|
| Cat (*Felis catus*) | Mammary carcinoma subtypes, alimentary lymphoma, injection-site sarcoma, oral SCC | Feline lymphoma has some molecular subtyping |
| Chicken (*Gallus gallus*) | Marek's disease T-cell lymphoma, ALV-associated bursal lymphoma | Viral etiology; well-characterized driver landscape |
| Mouse (*Mus musculus*) | Spontaneous mammary tumors (by strain), hepatocellular carcinoma, lung adenocarcinoma | Restrict to spontaneous tumors per Phase 1 decision |
| Horse (*Equus caballus*) | Melanoma (grey horses), squamous cell carcinoma, lymphoma | Grey horse melanoma has KIT/driver data |

**Tier 3 — Expect broad-category or species-level data only**

Cattle, ferret, rabbit, shark/elasmobranch, marine mammals (cetaceans), reptiles, amphibians (Lucké renal carcinoma in leopard frog), other fish species

For Tier 3: document all molecular features that exist in the literature; include in KG at whatever granularity the data supports; flag all entries for potential future subtype upgrade.

### Data collection protocol (per entry)
For each cancer subtype × species record:
```
cancer_type_label:        [string]
mondo_id:                 [CURIE or LOCAL: ID]
ncbi_taxon_id:            [CURIE, e.g., NCBITaxon:9615]
evidence_level:           [subtype | broad_category | species_level]
n_studies:                [integer]
n_cases_approx:           [integer]
driver_genes:             [list: HGNC_symbol, ortholog_PANTHER_id, alteration_type_SO, role]
activated_pathways:       [list: Reactome_ID]
molecular_subtypes:       [list: label, definition_pmid]
mutational_signatures:    [list: COSMIC_SBS_ID, contribution_range]
pmids:                    [list]
notes:                    [string]
```

### Output
- `curation/raw/[species]_cancer_profiles.tsv` per species
- Running log of Mondo term gap requests (feeding 1d)

---

## Phase 4: Ortholog Mapping and Cross-Species Feature Alignment (Weeks 14–20)

### 4a. Driver gene ortholog mapping
- For every non-human driver gene, map to human HGNC ortholog via:
  - **PANTHER** (primary): best 1:1 ortholog calls
  - **ENSEMBL Compara**: synteny-supported orthologs
  - **Alliance of Genome Resources (AGR)**: validation and cross-check
- Flag: 1:1 orthologs (high confidence) vs. gene family members (requires manual review)
- Record mapping confidence per gene pair

### 4b. Pathway-level normalization
- Map all pathway activations to Reactome IDs using the Reactome hierarchy
- Normalize to a consistent level of hierarchy (avoid over-splitting into sub-pathways or over-merging into top-level categories)
- Suggested level: Reactome "pathway" tier (not "reaction"), e.g., "PI3K/AKT Signaling" not individual reactions

### 4c. Cross-species similarity scoring
For each pair of cancer subtypes (one human reference, one animal):

**Driver gene Jaccard similarity:**
```
J_genes = |ortholog-normalized driver genes (A ∩ B)| / |ortholog-normalized driver genes (A ∪ B)|
```

**Pathway overlap score:**
```
J_pathways = |Reactome pathways (A ∩ B)| / |Reactome pathways (A ∪ B)|
```

**Mutational signature cosine similarity** (where data exists in both):
```
cos_sim = dot(sig_vector_A, sig_vector_B) / (|sig_vector_A| × |sig_vector_B|)
```

**Composite similarity score:**
- Weighted average; weight by data completeness
- If signature data is missing for one species, weight genes/pathways higher

### 4d. SSSOM mapping predicate assignment
Map composite score to SSSOM predicates:

| Score range | SSSOM predicate | Interpretation |
|---|---|---|
| ≥ 0.7 | `skos:exactMatch` | Strong molecular equivalence |
| 0.4–0.69 | `skos:closeMatch` | Substantial shared features |
| 0.2–0.39 | `skos:relatedMatch` | Partial feature overlap |
| < 0.2 | No mapping | Insufficient similarity |

Document score, component scores, and evidence PMIDs in each SSSOM mapping row.

### Output
- `ortholog_mapping/driver_gene_orthologs.tsv`
- `similarity/pairwise_cancer_similarity_scores.tsv`
- `mappings/cross_species_cancer_equivalences.sssom.tsv`

---

## Phase 5: Knowledge Graph Construction (Weeks 18–24)

### 5a. Node files (KGX format: nodes.tsv)

| Node type | ID namespace | Required columns |
|---|---|---|
| Cancer subtype | MONDO: or LOCAL: | id, name, category, in_taxon, description |
| Gene | HGNC:, MGI:, ZFIN:, etc. | id, name, category, in_taxon |
| Pathway | REACT: | id, name, category |
| Molecular subtype | LOCAL: | id, name, category, defined_in_pmid |

### 5b. Edge files (KGX format: edges.tsv)

| Edge type | Subject | Predicate | Object | Evidence columns |
|---|---|---|---|---|
| Gene→Disease (driver) | Gene ID | `biolink:contributes_to` | Cancer MONDO ID | species_context_qualifier, gene_role, alteration_type (SO), evidence_level, publications |
| Disease→Pathway | Cancer MONDO ID | `biolink:related_to` *(interim; pending `biolink:DiseaseToPathwayAssociation` proposal)* | REACT ID | pathway_activation_evidence, evidence_level, publications |
| Disease→Disease (cross-species similarity) | Cancer A (human) | `biolink:similar_to` | Cancer B (animal) | similarity_score, gene_jaccard, pathway_jaccard, signature_cosine, feature_basis, similarity_tier, publications |
| Gene→Gene (ortholog) | Gene A | `biolink:orthologous_to` | Gene B | ortholog_confidence; reuse Monarch existing where possible |

### 5c. SSSOM file
- Columns per SSSOM spec: `subject_id`, `subject_label`, `predicate_id`, `object_id`, `object_label`, `mapping_justification`, `similarity_score`, `comment`, `publications`
- One row per cross-species cancer equivalence assertion

### 5d. Validation
- Run KGX validator on node/edge files
- Spot-check known well-established equivalences (e.g., canine osteosarcoma ↔ human osteosarcoma, canine DLBCL ↔ human DLBCL GCB subtype) — these should score highly
- Check for broken CURIEs, missing required columns, predicate consistency
- Internal review by comparative oncologist before submission

### Output
- `kg/nodes.tsv`
- `kg/edges.tsv`
- `mappings/cross_species_cancer_equivalences.sssom.tsv`

---

## Phase 6: Integration and Dissemination (Weeks 22–28)

- **Monarch KG submission**: coordinate with Monarch team on ingestion pipeline; provide KGX files and schema documentation
- **Biolink Model PRs**: submit accepted proposals from Phase 1e (DiseaseToPathwayAssociation, alteration_type qualifier) as formal PRs once they have been discussed and approved as issues
- **Mondo PRs**: submit accepted new terms as PRs to Monarch disease ontology
- **Curation manual**: document the full curation protocol (data collection, evidence standards, scoring) so the resource can be maintained and extended as new literature emerges
- **Methods publication**: describe the resource, curation approach, and key findings from the cross-species similarity analysis

---

## Resource Index

### Primary data sources
| Resource | URL/Access | Use |
|---|---|---|
| Mondo Disease Ontology | mondo.monarchinitiative.org | Cancer type IDs, cross-species scope |
| Monarch KG | monarchinitiative.org | Integration target; existing disease-gene data |
| COSMIC CGC | cancer.sanger.ac.uk/census | Human driver genes |
| COSMIC Signatures | cancer.sanger.ac.uk/signatures | Mutational signature reference |
| TCGA / cBioPortal | cbioportal.org | Human molecular subtypes, pathway data |
| Reactome | reactome.org | Pathway IDs |
| PANTHER | pantherdb.org | Ortholog mapping |
| ENSEMBL Compara | ensembl.org | Ortholog mapping, synteny |
| Alliance of Genome Resources (AGR) | alliancegenome.org | Cross-species gene/disease links |
| ZFIN | zfin.org | Zebrafish cancer models |
| CCOGC | — | Canine tumor genomics |
| NCI COTC | — | Canine clinical + molecular data |
| OncoTree | oncotree.mskcc.org | Human cancer subtype hierarchy |
| NCIt | ncithesaurus.nci.nih.gov | Cancer terminology |
| Open Targets | platform.opentargets.org | Gene-disease evidence (human) |
| DisGeNET | disgenet.org | Disease-gene associations including animal models |
| MSigDB | gsea-msigdb.org | Cancer gene sets and hallmark signatures |
| GEO / ArrayExpress | ncbi.nlm.nih.gov/geo | Cross-species tumor expression datasets |

### KG tooling
| Tool | Use |
|---|---|
| KGX | Knowledge graph exchange format; validation |
| LinkML | Schema definition language (Biolink is in LinkML) |
| SSSOM toolkit | Generate and validate SSSOM mapping files |
| OAK (ontology-access-kit) | Programmatic Mondo/NCIt access |

---

## Directory Structure (proposed)

```
cancer-genes-lifewide/
├── curation/
│   ├── raw/                        # Per-species TSVs from literature mining
│   ├── human_cancer_profiles.tsv   # Phase 2 reference set
│   └── curation_manual.md          # Protocol and evidence standards
├── ontology/
│   ├── term_gap_requests.tsv       # Mondo terms to request
│   └── local_interim_ids.tsv       # LOCAL: IDs pending Mondo acceptance
├── ortholog_mapping/
│   └── driver_gene_orthologs.tsv
├── similarity/
│   └── pairwise_cancer_similarity_scores.tsv
├── mappings/
│   └── cross_species_cancer_equivalences.sssom.tsv
├── kg/
│   ├── nodes.tsv                   # KGX nodes
│   └── edges.tsv                   # KGX edges
├── schema/
│   └── biolink_extension.yaml      # LinkML extension for new predicates
└── WORKPLAN.md
```
