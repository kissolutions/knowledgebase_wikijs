# Project State Manifest — draft v0.1

The Project State Manifest gives tools a readable snapshot of a developing engineering project. It brings workflow, declared acceptances, validation results, open-item references, file revisions and recent history together for dashboard use and AI inquiry.

**Status — proposal for storyboarding.** The XML contract and synthetic example are available. Live source adapters, scheduled reconciliation and a dashboard remain to be implemented.

See the [SEBoK design rationale](project-state-manifest-sebok-rationale.md) for the supporting concepts, local design choices and review limitations.

## Header and dependencies

Start with a project header, similar to source-file declarations and imports. Declare project identity and the framework components used to interpret its records.

- Every manifest declares `knowledgebase_wikijs` as its core dependency.
- Declare each participating domain, including multiple domains when applicable.
- Declare applicable templates or other components when their versions matter.
- Record Starting version, Last reconciled and Domain version for dependencies and their relevant template files.
- Keep project manifest revisions, template versions, framework commits and project file revisions in their respective fields.

Each dependency can list its relevant template files, including those supplied by the core. Use a stable local template ID and readable name, the repository-relative source path, and an optional reference to the instantiated project file in Sources. A versioned filename belongs in the particular observation's location when it changes between releases.

| Comparison | Meaning |
|---|---|
| Starting version | The version or commit used when this project adopted the dependency or instantiated this template. Preserve it across subsequent checks. For a mid-project adoption, record only a known origin. |
| Currently in use | The version or commit actually applied to this project, supported by the project source or adoption evidence. This can differ from all upstream observations. |
| Last reconciled | The version or commit observed in the project workspace at its most recent successful reconciliation. |
| Domain version | The version or commit observed in the supplying domain or core repository, with observation time and availability. |

The synthetic PER started on template 1.2. The reconciler observed 1.2 in the project workbook and 1.4 in the domain. The dashboard can show “Domain update available.” R03 is the project workbook’s own revision.

Read Last reconciled from the project workspace and Domain version from the supplying repository independently. Preserve Starting version and prior manifest revisions. If a source is unavailable, record the failed check and retain the timestamp of its last successful observation. Compare versions of the same dependency or template. A difference flags a review. Starting version or release history can establish whether the domain advanced during the project. The PE decides whether to adopt the update.

The list covers relevant templates selected from each dependency. An omitted template is outside this manifest's recorded coverage. Discovery of domain template catalogs is future adapter work.

Unknown versions can be omitted and described in a note. A declaration provides context for interpretation. A dependency mismatch becomes a review finding. Import declarations do not download packages or execute them.

## First draft contract

Use the [XML schema](../schemas/project-state/project-state-v0.1.xsd) and [synthetic controls example](../examples/project-state/controls-storyboard.xml). Namespace `urn:kis:project-state:0.1` identifies the draft format.

| Section | Meaning |
|---|---|
| Header | Project identity, core/domain/component dependencies and their relevant template comparisons |
| Sources | Registered file locations, project revisions, optional hashes, availability and last observation |
| Workflow | Milestone, playbook and process nodes, readable state, custom labels, supporting evidence and relationships |
| Acceptances | Observed declarations of acceptance, intended use, scope, revision, authority and exceptions, linked to evidence |
| Validations | Readable check name, basic result, optional output references, review flag and explanation |
| Attention | References to originating issues, RFIs, punch items or other concerns, with explicit open status and workflow associations |
| History | A short sourced extract from the Project Status Log |
| Reconciliation | Observation time, coverage and findings about discrepancies or unavailable data |

Only the header and document identity are mandatory for a minimal manifest. Add sections as information becomes available. Missing information means unknown or unobserved. A missing section cannot justify a zero count or a completed status.

Local IDs connect entries within this document. `evidence/@record` identifies the actual originating record, such as a PER issue, scope or WP. `evidence/@revision` identifies the revision applicable to that observation or run. It can differ from the source's latest observed revision.

The schema checks XML structure and basic field types. A consumer also checks that local references resolve to the intended types and reports ambiguous or duplicate source mappings. A well-formed document conveys no engineering acceptance by itself.

Starting version records origin. A formally approved baseline additionally needs scope, authority and evidence of its designation. Use the existing acceptance and baseline references for that purpose.

## Workflow behavior

The project’s Project State Manifest is the authoritative record of each playbook’s current state for that project. Record it on the playbook’s workflow node. Dashboards and archive views read that field, including its basis. The PE can declare a state directly in the manifest with a name and date. Supporting project records can be linked when available.

Reconciliation may refresh an inferred state from project evidence. When evidence conflicts with a declared state, retain the declaration and record the discrepancy for PE review. A later PE declaration can revise it. A playbook state applies to that playbook alone. Milestone acceptance has its own scope and evidence.

Project work can advance, branch, repeat and resume in any useful order. The manifest records the evidence and declared judgments available at its observation time. Relationships such as `supports` and `informs` describe the workflow context. They impose no execution order.

State text and labels are open vocabulary. Examples include Accepted with exceptions, Draft, Proposal, Tool Work and Hail Mary. A state identifies whether it is declared, inferred or unknown and can cite its author, time and originating record. Acceptance entries retain the exact scope and intended use authorized in the source evidence.

An XML label alone cannot establish an acceptance. Preserve the supporting evidence. Unknown attribution or revisions remain unknown.

### When a playbook changes

Bind each recorded playbook state to the definition used on the project. Use the node’s existing `definition` for the file at an immutable repository revision and `version` for the playbook’s published version label when available. Pin the lifecycle or playbook that defines the milestone sequence as well as any separately versioned procedure whose state is tracked. For older entries with an unknown basis, record that uncertainty. An upstream revision prompts comparison. The PE can keep the project's adopted revision.

Keep the project workflow node ID stable across reconciliations and archive the manifest revision before adopting a changed definition. Read display order and milestone designations from the adopted definition. Match by stable identity and scope. A reused number, title or list position alone cannot establish continuity.

| Change in adopted definition | Treatment of project state |
|---|---|
| Milestone inserted | Give it a new project node ID. Its state starts unknown unless project evidence establishes a state. |
| Milestone removed | Omit it from the active sequence. Preserve its state, acceptance and evidence in the previous manifest revision. Retain a historical node if active records still reference it. Never reuse its ID. |
| Milestone moved or renumbered | Keep the same node ID and scoped acceptance when the work and criteria are equivalent. Update its display position. Review affected links if prerequisites changed. |
| Scope or acceptance criteria changed, or identity is ambiguous | Preserve the earlier decision against its original revision and scope. Record a reconciliation finding for the PE and flag affected validations. Establish the state for the revised scope from applicable evidence. |

For example, if a new milestone takes the M2 slot and Engineering Inventory moves to M3, the inventory evidence still belongs to the inventory node. The new M2 starts with its own ID. An earlier inventory acceptance can still be shown with its original scope and revision.

## Validation badges

Use the existing script or rule's readable name and basic outcome. Optional references point to the rule and its output. A script completion error is `run-error`; it does not establish that the engineering design failed a check.

| Stored result | Normal badge |
|---|---|
| passed | Passed |
| findings | Findings |
| not-run | Not run |
| run-error | Run error |
| unknown | Unknown |

When `review-needed="true"`, display Needs review and expose the last result alongside its reason. For example, a check previously passed using schedule A and now needs review because schedule B arrived. Preserve the previous result and date.

Version changes can prompt review of linked checks. A changed revision alone does not establish that every previous result is invalid. Record a reason and affected scope when evidence supports that relationship. PE disposition or a new run can clear a review flag with supporting evidence. A changed file that cannot be mapped confidently produces a reconciliation finding for inquiry.

This first draft requires no dependency graph for every validation input. Populate known evidence links and expand them only where they support useful impact review. A check without a recorded dependency does not prove freedom from impact.

## Attention badges and the thinking space

Keep authoritative issues, RFIs and punch items in their existing registers. The manifest carries enough observed information to display and navigate them. Free-text follow-up is grounded in those records and their source revisions.

For each workflow node, count distinct open attention items with a matching association. Count blocking items once, and count other incomplete items separately. If duplicate associations classify one item as both blocking and incomplete for the same purpose, blocking takes precedence and the consumer reports the discrepancy. A concern can be blocking for one purpose and incomplete for another. Show that qualification when present.

A badge can read `1 blocking · 1 incomplete`. Unknown dispositions stay visible as unclassified items. Project totals deduplicate originating records across nodes. Node totals use direct associations in this draft; hierarchy rollups require an explicit selection of scope. Unavailable or incompletely observed registers need a coverage indicator, even if the last observed count is zero.

Clicking a validation or attention badge gives the AI agent the human-readable name, scope, source references, observation time and available output needed to investigate. Sensitive project records stay in approved project storage.

## Storyboard for the synthetic example

The XML is illustrative throughout. Referenced project files, people, results and approvals are fictional and are not supplied as real evidence.

| Workflow card | State and labels | Attention badge | Validation |
|---|---|---|---|
| Source and Scope | Accepted with exceptions | 0 blocking · 1 incomplete | Scope responsibilities reviewed — Passed |
| Engineering Inventory | Draft · Tool Work | 1 blocking · 1 incomplete | Inventory reconciliation — Needs review, previously Passed; equipment links — Findings |
| Architecture and Detailed Design | Proposal · Hail Mary | 0 blocking · 1 incomplete | Controller capacity reviewed — Not run |

The inventory review opens an inquiry explaining that schedule B arrived after a check against schedule A. The acceptance opens its PER decision and field exception. The architecture card shows ongoing work while the inventory question remains open. The history panel displays two sourced events. Reconciliation shows the unavailable field notes.

PER scope/WP dashboards can be opened through evidence references in this draft. A full structured export of their progress columns and relationships is a subsequent extension once the card behavior is reviewed.

## Reconciliation and archiving

A proposed reconciler reads registered sources and records what it successfully observed. It preserves explicit decisions, identifies differences, refreshes supported observations and records uncertainties. Conflicting declarations remain available for review. An unavailable source keeps its last observation time and availability status visible.

A current snapshot records the project condition. An issued archive preserves that condition at its cutoff. A baseline is a separately authorized configuration reference; package creation alone establishes no baseline.

The complete Project Status Log continues under [P17](project-status-log-standard.md). The manifest's short history provides dashboard context. Include both the complete log and the frozen state manifest when issuing a project archive under the applicable archive contract, alongside the evidence or documented external retention needed to interpret that state.

The archive's file inventory and checksums establish package integrity. The Project State Manifest describes the observed engineering and management context at the cutoff. Include the XML as an inventoried archive file. Record discrepancy dispositions before claiming the archive has a reconciled state.

## Open pilot questions

- Which status and label combinations are most useful on the first controls cards?
- Which real validation outputs can be consumed directly with minimal mapping?
- Which source changes can reliably flag a targeted check for review?
- How should purpose-qualified blockers and incomplete source coverage appear visually?

No scheduled reconciliation runs or production project migrations are introduced by this draft.
