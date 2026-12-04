# Project State schema changes

## Compatible v0.1 pilot extension — step dispositions

Add optional workflow-node `steps` with parent-local step IDs, active flags, constrained step states, short results, evidence and scoped New Info/Impacted overlays. Old manifests remain valid with the updated XSD. The namespace/schema-version remains 0.1; earlier XSD copies need updating before accepting the new elements.

The renderer joins step metadata by ID, displays missing dispositions as Not recorded, retains unmapped records for review and permits parallel active steps. Definitions remain external to project state. No existing milestone/playbook identifiers, sequence or acceptance decisions are changed. Individual step verification does not grant milestone acceptance or alter donut progress.

Validation: 19 project-state tests pass, including previous reconciliation tests and new schema/step-display regression checks. The blank and controls examples validate with the extended XSD; a new synthetic setup example demonstrates recorded dispositions.
