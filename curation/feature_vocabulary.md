# Phase 1b: Feature Vocabulary Reference

Controlled vocabularies for each comparison axis used in cross-species cancer curation.
All curators must use these identifiers and controlled values when populating per-species
cancer profile TSVs (Phase 3).

---

## 1. Driver genes

**Identifier:** HGNC symbol (human gene) or species-specific symbol with PANTHER ortholog ID

**Format in curation TSVs:**
```
GENE_SYMBOL|PANTHER_ID|ALTERATION_TYPE|ROLE|EVIDENCE_TYPE
```

**Alteration types** (from Sequence Ontology):
| Label | SO term | Description |
|---|---|---|
| missense_variant | SO:0001583 | Single amino acid substitution |
| nonsense_variant | SO:0001587 | Premature stop codon |
| frameshift_variant | SO:0001589 | Insertion/deletion causing frame shift |
| splice_site_variant | SO:0001629 | Affects splice donor/acceptor |
| copy_number_gain | SO:0001742 | Gene/region amplification |
| copy_number_loss | SO:0001743 | Homozygous or hemizygous deletion |
| structural_variant | SO:0001537 | Rearrangement, fusion, inversion |
| transcriptional_upregulation | SO:0001889 | Increased expression without structural change |
| transcriptional_downregulation | SO:0001888 | Decreased expression without structural change |
| any_alteration | — | Use when study reports recurrent alteration without specifying type |

**Gene role:**
| Value | Meaning |
|---|---|
| oncogene | Gain-of-function promotes tumor growth |
| tumor_suppressor | Loss-of-function permits tumor growth |
| fusion_partner | Involved in oncogenic gene fusion |
| context_dependent | Acts as oncogene or TSG depending on context |
| unknown | Role not established |

**Evidence type:**
| Value | Meaning |
|---|---|
| recurrent_somatic_mutation | Identified in ≥2 independent tumor samples |
| functional_validation | In vitro or in vivo functional evidence |
| expression_correlation | Expression level correlated with tumor phenotype |
| germline_predisposition | Germline variant associated with cancer risk |
| inferred_from_pathway | Inferred from pathway activation without direct mutation data |

---

## 2. Pathways

**Identifier:** Reactome stable ID (format: `R-HSA-XXXXXXX` for human; `R-[species]-XXXXXXX` for other species)

Use the **human Reactome pathway ID** as the canonical reference even for non-human data,
to enable cross-species comparison. Record the original species pathway ID in notes if different.

**Recommended pathway granularity:** Use Reactome "pathway" level (not sub-pathway or top-level superpathway).
Aim for pathways with 10–200 gene members.

**Minimum required pathways to assess for each cancer type:**

| Pathway | Reactome ID | Relevance |
|---|---|---|
| PI3K/AKT Signaling | R-HSA-9006931 | Growth, survival, frequent in many cancers |
| MAPK/ERK Signaling | R-HSA-5673001 | Proliferation, differentiation |
| WNT Signaling | R-HSA-195721 | Stem cell, epithelial cancers |
| TP53 Regulation | R-HSA-5633007 | Cell cycle, apoptosis |
| RB1 Cell Cycle | R-HSA-69278 | G1/S checkpoint |
| Notch Signaling | R-HSA-157118 | T-ALL, other hematologic |
| JAK-STAT Signaling | R-HSA-1280215 | Hematologic cancers, cytokine signaling |
| DNA Repair (HDR) | R-HSA-5693538 | Genomic stability |
| MYC Transcription | R-HSA-9009245 | Broad oncogenic role |
| TGF-beta Signaling | R-HSA-170834 | EMT, metastasis |
| Hedgehog Signaling | R-HSA-5358351 | Basal cell carcinoma, medulloblastoma |
| VEGF/Angiogenesis | R-HSA-194138 | Tumor vasculature |
| Chromatin Remodeling | R-HSA-3247509 | Epigenetic dysregulation |
| NF-kB Signaling | R-HSA-9006927 | Inflammation, lymphomagenesis |
| KIT Signaling | R-HSA-1433557 | Mast cell tumors, GIST |

**Activation evidence levels:**
| Value | Meaning |
|---|---|
| direct_mutation | Driver mutation in pathway gene confirmed |
| expression_upregulation | Expression of pathway genes elevated |
| phosphoproteomic | Activated pathway members detected by phosphoproteomics |
| functional_assay | Pathway activation confirmed by reporter/inhibitor assay |
| inferred | Inferred from upstream driver mutation without direct evidence |

---

## 3. Molecular subtypes

**Identifier:** Literature-defined label + defining publication PMID

No universal controlled vocabulary exists for molecular subtypes across all cancer types.
Use the following naming conventions:

- For cancers with established human subtype systems, use the established label verbatim:
  - DLBCL: `GCB` / `ABC` / `PMBL` / `BN2` / `EZB` / `MCD` / `N1` / `ST2` / `A53`
  - Breast: `Luminal_A` / `Luminal_B` / `HER2_enriched` / `Basal_like` (PAM50)
  - Medulloblastoma: `WNT` / `SHH` / `Group3` / `Group4`
- For non-human cancers with proposed but not universally accepted subtypes, use:
  `[species_abbrev]_[cancer_abbrev]_[subtype_label]` and cite defining PMID
  Example: `canine_DLBCL_GCB`, `canine_DLBCL_T-cell`
- Record subtype system name and reference alongside the label

**Subtype confidence:**
| Value | Meaning |
|---|---|
| established | Widely accepted; multiple independent validations |
| proposed | Defined in ≥1 study, not yet independently validated |
| inferred | Assigned by analogy from molecular features, not directly subtyped |

---

## 4. Mutational signatures

**Identifier:** COSMIC mutational signature ID (v3.4+)

Format: `SBS[N]` (single base substitution), `DBS[N]` (doublet), `ID[N]` (small indel)

Reference: COSMIC Signatures v3.4 (May 2024)
URL: cancer.sanger.ac.uk/signatures

**Key signatures for cross-species work:**

| Signature | Etiology | Relevant cancers |
|---|---|---|
| SBS1 | Spontaneous deamination of 5-methylcytosine (age-related) | Ubiquitous; baseline aging signal |
| SBS2 / SBS13 | APOBEC cytidine deaminases | Bladder, cervical, lung, head&neck |
| SBS4 | Tobacco smoking | Lung, head&neck |
| SBS6 / SBS15 | Defective DNA MMR (MSI) | Colorectal, gastric, endometrial |
| SBS7a/b | UV radiation | Melanoma, skin SCC |
| SBS10a/b | POLE proofreading mutations | Colorectal, endometrial (ultramutator) |
| SBS17a/b | Unknown; associated with TSOPII inhibition | Gastric, esophageal, colorectal |
| SBS18 | Reactive oxygen species | Neuroblastoma, some carcinomas |
| SBS22 | Aristolochic acid | Urothelial |
| SBS31 / SBS35 | Platinum chemotherapy | Treatment-related |

**Recording format:**
```
SBS_ID|contribution_range|evidence_source
```
Example: `SBS7a|0.3-0.6|PMID:12345678`

Contribution range = proportion of total mutations attributed to this signature (0–1).
Use a range if multiple studies report variable contributions.

---

## 5. Species identifiers

Always use NCBI Taxonomy IDs (CURIEs with prefix `NCBITaxon:`).

| Common name | NCBI Taxon ID | Notes |
|---|---|---|
| Human | NCBITaxon:9606 | Reference species |
| Dog | NCBITaxon:9615 | *Canis lupus familiaris* |
| Cat | NCBITaxon:9685 | *Felis catus* |
| Horse | NCBITaxon:9796 | *Equus caballus* |
| Cattle | NCBITaxon:9913 | *Bos taurus* |
| Ferret | NCBITaxon:9669 | *Mustela putorius furo* |
| Mouse | NCBITaxon:10090 | *Mus musculus* |
| Rat | NCBITaxon:10116 | *Rattus norvegicus* |
| Chicken | NCBITaxon:9031 | *Gallus gallus* |
| Zebrafish | NCBITaxon:7955 | *Danio rerio* |
| Tasmanian devil | NCBITaxon:9305 | *Sarcophilus harrisii* |
| Shark (spiny dogfish) | NCBITaxon:7801 | *Squalus acanthias* — most studied elasmobranch |
| African clawed frog | NCBITaxon:8355 | *Xenopus laevis* — Lucké tumor work |
| Northern leopard frog | NCBITaxon:8404 | *Rana pipiens* — Lucké renal carcinoma |

---

## 6. Evidence levels

Used on all curation entries to indicate the strength of evidence for a molecular feature.

| Level | Code | Criteria |
|---|---|---|
| Strong | A | ≥2 independent studies, ≥20 total tumor samples, functional validation in ≥1 study |
| Moderate | B | ≥2 independent studies OR 1 study with ≥20 samples |
| Limited | C | 1 study, <20 samples, or small case series |
| Inferred | D | No direct molecular study; inferred from related species/tumor type or pathway logic |
| Insufficient | E | Mentioned in literature but insufficient data to characterize; flag for future upgrade |

---

## 7. Anatomical location

**Identifier:** UBERON term ID (preferred) or CL (Cell Ontology) term ID for cell-of-origin

Format: `UBERON:XXXXXXX` or `CL:XXXXXXX`

Retrieve from: uberon.org or the OLS (Ontology Lookup Service)

Use the most specific applicable UBERON term. If the cancer is defined by cell of origin
rather than tissue, use a CL term.

Examples:
- Spleen: UBERON:0002106
- Liver: UBERON:0002107
- Bone marrow: UBERON:0002371
- Peripheral blood: UBERON:0000178
- B-cell: CL:0000236
- T-cell: CL:0000084
- Mast cell: CL:0000097
- Histiocyte/macrophage: CL:0000235
- Vascular endothelial cell: CL:0000071
