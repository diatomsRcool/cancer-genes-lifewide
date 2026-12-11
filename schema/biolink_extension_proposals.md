# Proposed Biolink Model Extensions

Drafted proposals for submission as GitHub issues to the biolink/biolink-model repository.
Submit these before finalizing the KG edge schema to avoid having to redesign edges later.

---

## Proposal 1: `biolink:DiseaseToPathwayAssociation`

**Type:** New association class and predicate

**Current state:** `biolink:gene_to_pathway_association` exists (Gene → Pathway), but there
is no standard association class for Disease → Pathway. The closest workaround is
`biolink:related_to`, which is semantically too broad.

**Proposed addition:**

```yaml
classes:
  disease to pathway association:
    is_a: association
    description: >-
      An association between a disease and a biological pathway, indicating that
      the pathway is characteristically activated, inactivated, or dysregulated
      in the context of that disease.
    slot_usage:
      subject:
        range: disease
        description: the disease in which the pathway is dysregulated
      predicate:
        subproperty_of: related to
      object:
        range: pathway
        description: the pathway that is dysregulated in the disease
      qualifiers:
        description: >-
          Evidence type for pathway activation (direct_mutation, expression_upregulation,
          phosphoproteomic, functional_assay, inferred)

slots:
  has pathway activity:
    is_a: related to
    description: >-
      Holds between a disease and a pathway that is characteristically active,
      inactive, or dysregulated in that disease context.
    domain: disease
    range: pathway
    exact_mappings:
      - RO:0002331  # involved in (closest RO analog)
```

**Rationale:** Disease-pathway associations are a fundamental unit of cancer biology
knowledge. They are distinct from gene-pathway associations (which are well-covered) and
are needed to represent pathway-level cross-species comparisons without routing through
individual gene intermediaries. Multiple KGs (OpenTargets, DisGeNET) represent this
association type but use non-Biolink predicates; standardization would improve
interoperability.

**Interim workaround:** `biolink:related_to` with `category: biolink:Association`; mark
in comment column as "pending DiseaseToPathwayAssociation proposal".

---

## Proposal 2: `alteration_type` qualifier on `GeneToDiseaseAssociation`

**Type:** New qualifier slot on existing association class

**Current state:** `biolink:GeneToDiseaseAssociation` captures that a gene is associated
with a disease, but has no standard slot for the type of genomic alteration (mutation,
deletion, amplification, fusion, expression change). This information is currently placed
in free-text `description` fields or non-standard columns.

**Proposed addition:**

```yaml
slots:
  alteration type qualifier:
    is_a: qualifier
    description: >-
      The type of genomic or molecular alteration in the subject gene that is
      associated with the object disease. Uses Sequence Ontology terms.
    domain: gene to disease association
    range: sequence_variant_qualifier_enum  # or SO term string
    examples:
      - value: SO:0001583
        description: missense_variant
      - value: SO:0001743
        description: copy_number_loss
      - value: SO:0001742
        description: copy_number_gain

  gene role qualifier:
    is_a: qualifier
    description: >-
      The functional role of the gene in the disease context (oncogene, tumor
      suppressor, fusion partner, etc.)
    domain: gene to disease association
    range: GeneRoleEnum
```

**Rationale:** Alteration type is critical for distinguishing, e.g., TP53 deletion (TSG
loss) from KRAS gain-of-function mutation. This distinction is essential for cross-species
comparisons where the same gene may be altered by different mechanisms across species.

---

## Proposal 3: Register `infores:cancer-genes-lifewide`

**Type:** New Information Resource registration

**Repository:** biolink/information-resource-registry

```yaml
cancer-genes-lifewide:
  name: Cancer Genes Lifewide
  description: >-
    A manually curated cross-species cancer knowledge graph resource representing
    molecularly-grounded equivalences between cancer subtypes across all vertebrate
    species, based on shared driver genes, pathway activation patterns, molecular
    subtypes, and mutational signatures.
  url: https://github.com/diatomsRcool/cancer-genes-lifewide
  license: CC-BY-4.0
  knowledge_level: knowledge_assertion
  agent_type: manual_agent
```

**Priority:** File this first — it is required to use as `primary_knowledge_source` on
Disease-Disease and Disease-Pathway edges.

---

## Filing order recommendation

1. **infores registration** (Proposal 3) — file first; no dependencies; unblocks edge authoring
2. **DiseaseToPathwayAssociation** (Proposal 1) — file as a Biolink issue; include example use case from this project
3. **alteration_type qualifier** (Proposal 2) — file after Proposal 1 is accepted; lower priority since the information can be stored in comment columns in the interim
