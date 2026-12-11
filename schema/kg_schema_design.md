# Phase 1c: KG Schema Design

This document defines the schema for the cross-species cancer KG extension onto Monarch KG.
All design decisions are grounded in the current Biolink Model (v4.x) as retrieved from
the canonical YAML at biolink/biolink-model on GitHub.

---

## Node types

| Node type | Biolink category | ID namespace | Example |
|---|---|---|---|
| Cancer subtype | `biolink:Disease` | `MONDO:` or `LOCAL:` | `MONDO:0009807` (osteosarcoma) |
| Gene | `biolink:Gene` | `HGNC:`, `MGI:`, `ZFIN:`, `RGD:`, `FB:`, `WB:` | `HGNC:11998` (TP53) |
| Pathway | `biolink:Pathway` | `REACT:` | `REACT:R-HSA-5633007` (TP53 Regulation) |
| Organism | `biolink:OrganismTaxon` | `NCBITaxon:` | `NCBITaxon:9615` (dog) |
| Anatomy | `biolink:GrossAnatomicalStructure` or `biolink:Cell` | `UBERON:`, `CL:` | `UBERON:0002106` (spleen) |

Disease nodes that are pending Mondo acceptance use `LOCAL:` prefix CURIEs defined in
`ontology/term_gap_requests.tsv`. These will be replaced with Mondo IDs upon acceptance.

---

## Edge types

### Edge 1: Disease → Gene (driver mutation)
**Association class:** `biolink:DiseaseToDiseaseAssociation` is NOT used here.
Use the standard Biolink direction: **Gene → Disease** (`biolink:GeneToDiseaseAssociation`).

| Column | Value |
|---|---|
| subject | Gene ID (HGNC, MGI, ZFIN, etc.) |
| predicate | `biolink:contributes_to` |
| object | Disease ID (MONDO:) |
| category | `biolink:CausalGeneToDiseaseAssociation` |
| knowledge_level | `knowledge_assertion` |
| agent_type | `manual_agent` |
| primary_knowledge_source | `infores:pubmed` |
| publications | pipe-delimited PMIDs: `PMID:12345678\|PMID:87654321` |
| species_context_qualifier | NCBITaxon CURIE of the species in which this was observed |
| gene_role | `oncogene \| tumor_suppressor \| fusion_partner \| context_dependent` |
| alteration_type | SO term CURIE (e.g., `SO:0001583` for missense_variant) |
| alteration_type_label | Human-readable label (e.g., `copy_number_gain`) |
| evidence_level | A/B/C/D/E (from feature_vocabulary.md) |

**Rationale:** Monarch KG uses Gene → Disease direction universally for gene-disease
associations. Deviating would break cross-KG queries. The `species_context_qualifier`
column is a Biolink-standard qualifier column used to record which species the association
was observed in, enabling cross-species filtering.

---

### Edge 2: Disease → Pathway (pathway activation)
**Status:** PROPOSED EXTENSION — `biolink:DiseaseToPathwayAssociation` does not currently
exist in Biolink. Using `biolink:related_to` as interim predicate pending a Biolink issue/PR.

| Column | Value |
|---|---|
| subject | Disease ID (MONDO:) |
| predicate | `biolink:related_to` *(interim; proposed: `biolink:has_pathway_activity`)* |
| object | Pathway ID (REACT:) |
| category | `biolink:Association` *(interim; proposed: `biolink:DiseaseToPathwayAssociation`)* |
| knowledge_level | `knowledge_assertion` |
| agent_type | `manual_agent` |
| primary_knowledge_source | `infores:pubmed` |
| publications | pipe-delimited PMIDs |
| species_context_qualifier | NCBITaxon CURIE |
| pathway_activation_evidence | `direct_mutation \| expression_upregulation \| phosphoproteomic \| functional_assay \| inferred` |
| evidence_level | A/B/C/D/E |

**Action required:** File a Biolink Model GitHub issue proposing
`biolink:DiseaseToPathwayAssociation` before publication.

---

### Edge 3: Disease → Disease (cross-species molecular similarity)
**Association class:** `biolink:DiseaseToDiseaseAssociation` (exists in Biolink).

| Column | Value |
|---|---|
| subject | Disease ID, Species A (typically human reference) |
| predicate | `biolink:similar_to` |
| object | Disease ID, Species B |
| category | `biolink:DiseaseToDiseaseAssociation` |
| knowledge_level | `knowledge_assertion` |
| agent_type | `manual_agent` |
| primary_knowledge_source | `infores:cancer-genes-lifewide` *(new infores to register)* |
| publications | pipe-delimited PMIDs supporting the similarity assertion |
| similarity_score | Composite weighted score (0–1, see Phase 4 methods) |
| gene_jaccard | Jaccard similarity on ortholog-normalized driver gene sets |
| pathway_jaccard | Jaccard similarity on Reactome pathway sets |
| signature_cosine | Cosine similarity on COSMIC signature vectors (NA if unavailable) |
| feature_basis | Pipe-delimited list of features used: `driver_genes\|pathways\|signatures` |
| similarity_tier | `high \| moderate \| low` (maps to SSSOM predicate; see SSSOM section) |
| species_a_taxon | NCBITaxon CURIE for subject species |
| species_b_taxon | NCBITaxon CURIE for object species |
| evidence_level | A/B/C/D/E |

**Rationale:** `biolink:similar_to` exists (is_a: `related_to_at_instance_level`) and is
the most semantically appropriate predicate for molecular similarity assertions. The
similarity is directional only by convention (human reference as subject); biologically
it is symmetric.

---

### Edge 4: Disease → Organism (taxon scope)
**Association class:** `biolink:Association`

| Column | Value |
|---|---|
| subject | Disease ID (MONDO:) |
| predicate | `biolink:in_taxon` |
| object | NCBITaxon CURIE |
| category | `biolink:Association` |
| knowledge_level | `knowledge_assertion` |
| agent_type | `manual_agent` |
| primary_knowledge_source | `infores:pubmed` |
| publications | PMIDs establishing the cancer occurs in this species |

---

### Edge 5: Disease → Anatomy (location)
**Association class:** `biolink:DiseaseOrPhenotypicFeatureToLocationAssociation` (exists)

| Column | Value |
|---|---|
| subject | Disease ID (MONDO:) |
| predicate | `biolink:occurs_in` |
| object | UBERON: or CL: CURIE |
| category | `biolink:DiseaseOrPhenotypicFeatureToLocationAssociation` |
| knowledge_level | `knowledge_assertion` |
| agent_type | `manual_agent` |
| primary_knowledge_source | `infores:pubmed` or `infores:mondo` |
| publications | PMIDs (if from literature); empty if derived from Mondo |

---

### Edge 6: Gene → Gene (ortholog)
**Association class:** `biolink:GeneToGeneHomologyAssociation` (exists; reuse Monarch existing
data where possible, only add where Monarch lacks a specific pair)

| Column | Value |
|---|---|
| subject | Gene ID (non-human species) |
| predicate | `biolink:orthologous_to` |
| object | Gene ID (human HGNC) |
| category | `biolink:GeneToGeneHomologyAssociation` |
| knowledge_level | `knowledge_assertion` |
| agent_type | `computational_model` |
| primary_knowledge_source | `infores:panther` or `infores:ensembl` |
| ortholog_confidence | `one_to_one \| one_to_many \| many_to_many` |

---

## SSSOM file: cross-species disease equivalences

SSSOM (Simple Standard for Sharing Ontological Mappings) is used **in addition to** the
KG edges to represent cross-species disease equivalences as ontology-level mappings.
The SSSOM file is a separate deliverable that can be contributed directly to Monarch's
mapping infrastructure.

### Mapping predicate assignment (from similarity_tier)

| similarity_tier | Composite score | SSSOM predicate | Interpretation |
|---|---|---|---|
| high | ≥ 0.70 | `skos:exactMatch` | Strong molecular equivalence; cancers are biologically the same entity across species |
| moderate | 0.40–0.69 | `skos:closeMatch` | Substantial shared features; suitable as a comparative model |
| low | 0.20–0.39 | `skos:relatedMatch` | Partial feature overlap; related but not equivalent |
| none | < 0.20 | *(no mapping)* | Insufficient similarity |

### SSSOM column schema

| Column | Description |
|---|---|
| `subject_id` | Mondo ID of cancer in Species A (human reference) |
| `subject_label` | Human-readable label |
| `predicate_id` | `skos:exactMatch`, `skos:closeMatch`, or `skos:relatedMatch` |
| `object_id` | Mondo ID (or LOCAL:) of cancer in Species B |
| `object_label` | Human-readable label |
| `mapping_justification` | ECO term CURIE for justification type |
| `mapping_date` | ISO date |
| `author_id` | ORCID of curator |
| `similarity_score` | Composite score (0–1) |
| `gene_jaccard` | Driver gene Jaccard (0–1 or NA) |
| `pathway_jaccard` | Pathway Jaccard (0–1 or NA) |
| `signature_cosine` | Signature cosine similarity (0–1 or NA) |
| `feature_basis` | Features used in score: `driver_genes\|pathways\|signatures` |
| `species_a_taxon` | NCBITaxon CURIE for subject |
| `species_b_taxon` | NCBITaxon CURIE for object |
| `comment` | Curator notes on the mapping |
| `publications` | Pipe-delimited PMIDs supporting the mapping |

### ECO terms for mapping_justification

| Scenario | ECO term |
|---|---|
| Similarity based on shared driver gene orthologs | `ECO:0000360` (biological system reconstruction evidence) |
| Similarity based on shared pathway activation | `ECO:0001228` (reporter gene assay evidence) → use `ECO:0000360` as fallback |
| Expert review of literature | `ECO:0007650` (manual curation) |
| Computational similarity scoring | `ECO:0007653` (computational inference) |

Use `ECO:0007650` (manual curation) as the primary justification for all mappings in this
project, supplemented by `ECO:0007653` where the similarity score is algorithmically derived.

---

## Information Resource registration

The KG extension requires a new `infores` identifier to be registered with the Biolink
Information Resource Registry.

**Proposed infores:** `infores:cancer-genes-lifewide`

Steps:
1. File a PR to the Biolink `information-resource-registry` repository
2. Include: name, description, URL, contact, license
3. Use this infores as `primary_knowledge_source` on all Disease-Disease similarity edges
   and Disease-Pathway edges (which originate from this project's curation)

---

## KGX validation requirements

Before submission to Monarch:
- Run `kgx validate` on nodes.tsv and edges.tsv
- All subject/object IDs must resolve to a node in the node file or existing Monarch KG
- All Mondo IDs must be current (non-deprecated) or LOCAL: IDs with pending Mondo requests
- All predicates must be valid Biolink predicates (no typos, use underscore form)
- `knowledge_level` must be one of: `knowledge_assertion`, `logical_entailment`, `prediction`,
  `statistical_association`, `not_provided`
- `agent_type` must be one of: `manual_agent`, `automated_agent`, `computational_model`,
  `text_mining_agent`, `not_provided`

---

## Proposed Biolink extensions (file GitHub issues)

| Proposed addition | Rationale | Priority |
|---|---|---|
| `biolink:DiseaseToPathwayAssociation` class | No standard way to link disease to pathway activation; this is a common need across oncology KGs | High |
| `biolink:has_pathway_activity` predicate | Specific predicate for disease-to-pathway edges (domain: disease, range: pathway) | High |
| `infores:cancer-genes-lifewide` registration | Required for primary_knowledge_source on new edges | High |
| New qualifier: `alteration_type` on GeneToDiseaseAssociation | Currently no standard qualifier for the type of genomic alteration in a gene-disease association | Medium |
