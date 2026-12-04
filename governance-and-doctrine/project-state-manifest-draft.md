# Project State Manifest — draft v0.1

The Project State Manifest gives tools a readable snapshot of a developing engineering project. It brings workflow, declared acceptances, validation results, open-item references, file revisions and recent history together for dashboard use and AI inquiry.

**Status — v0.1 pilot.** The XML contract, reusable [Project Dashboard template](../templates/project-dashboard/README.md), renderer and synthetic storyboard are available. A [local file reconciliation pilot](project-state-reconciliation.md) is available. Domain/register adapters and scheduled reconciliation remain future work.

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

Use the following states for new workflow entries. Project labels such as Tool Work and Hail Mary can provide additional context. Missing or uncertain status can be shown as Unknown. A state identifies whether it is declared, inferred or unknown and can cite its author, time and originating record. Acceptance entries retain the exact scope and intended use authorized in the source evidence.

| State | Applies to | Meaning |
|---|---|---|
| Not Run | Playbook, milestone | Work has yet to start. |
| First Run | Playbook, milestone | An initial pass has produced an output. |
| In Progress | Playbook | Work is actively underway, during or between runs. |
| Needs Review | Playbook, milestone | Work explicitly awaits review. |
| New Info | Playbook, milestone | New information first changes project data at this scope. |
| Impacted | Playbook, milestone | Recorded impact assessment identifies work that may be affected by changed data. |
| Validated | Playbook | Applicable checks passed for the stated scope and revision. |
| Accepted | Playbook, milestone | A human accepted the stated scope and revision. Record any exceptions with the decision. |
| Rejected | Milestone | A human rejected the reviewed scope or revision. |
| Proposed | Milestone | The proposed checkpoint or milestone outcome awaits disposition. |

These states describe the available evidence. Projects may revisit a state or skip intermediate states as work progresses. A validation result and an acceptance each retain their independent evidence.

The dashboard gauge runs clockwise from the lower left through a 340° arc, leaving a 20° opening at the bottom. Milestones have the same 12° width on a typical gauge. If milestone density requires it, the gauge reduces their width uniformly to leave at least half the arc for playbooks. Each playbook receives an equal share of the remaining arc, divided around its milestones. The gauge uses a playbook’s explicit support link when available and otherwise groups a milestone with the preceding playbook.

Needs Review uses a yellow badge and a muted yellow outer strip. Impacted uses an orange badge and a muted orange outer strip. New Info uses a cyan badge and a muted cyan outer strip. The outer strips blend 70% of their badge color with 30% light neutral (#EDF1F5), retaining brightness with reduced saturation. Center strips preserve the recorded progress beneath these dispositions. Not Run uses the default track. First Run and In Progress use a bright green center strip. Validated fills the segment bright green and Accepted fills it darker green. Legacy Running entries display as In Progress.

Reconciliation examines new information from intake to identify the first meaningful change to project data, then assesses which other playbooks or milestones may be affected. Record New Info at the origin and Impacted with a reason at affected scopes. Work assessed as independent retains its progress color. Display order helps navigation. Impact findings determine the change markings. Needs Review remains available for an explicit review request.

An optional workflow node `change` element holds `status="New Info"` or `status="Impacted"` and a required `reason`. Optional source, actor and date attributes identify the assessment. Its display status overlays the recorded workflow state so the prior decision remains available. A pending acceptance review displays Needs Review when there is no current change disposition. Retain review flags and earlier acceptance records until a supported disposition addresses them. Resolving a change removes its active overlay and records the disposition in project history.

The dashboard can display an ordered playbook outline tied to the exact pinned definition. Step descriptions and expected outputs summarize that definition. Show project evidence at the level where it was recorded. The storyboard’s outlines use the synthetic example’s pinned controls definitions.


An XML label alone cannot establish an acceptance. Preserve the supporting evidence. Unknown attribution or revisions remain unknown.

### When a playbook changes

Bind each recorded playbook state to the definition used on the project. Use the node’s existing `definition` for the file at an immutable repository revision and `version` for the playbook’s published version label when available. Pin the lifecycle or playbook that defines the milestone sequence as well as any separately versioned procedure whose state is tracked. For older entries with an unknown basis, record that uncertainty. An upstream revision prompts comparison. The PE can keep the project's adopted revision.

Use a readable name unique within the playbook. An existing process name such as `PROC-CTL-M2-INVENTORY` is sufficient. Update the name when the work it describes changes. The manifest’s existing node IDs serve as local links to project evidence.

When a revision adds, removes, renames, reorders or changes the scope of a milestone or playbook entry, its author must describe the change in the governing playbook’s changelog. Identify the revisions, map the affected old names and positions to the new ones, and briefly explain changes in purpose, inputs or acceptance criteria. A simple range covers a uniform sequence shift.

**Illustrative changelog entry, v0.1 → v0.2.** Insert M2 “Source Readiness Review” after M1. Former M2 “Engineering Inventory” becomes M3 “Equipment and Point Inventory” and now takes the reviewed source list as input. Former M3–M6 become M4–M7 in their existing order with the same names and scope.

During reconciliation, compare names and positions, read the changelog, and check the old and new definitions. Preserve the previous manifest revision and its scoped decisions. In the example:

- The new M2 starts with unknown state until project evidence supports a judgment.
- The renamed inventory milestone keeps its earlier acceptance evidence against the scope and revision reviewed. Flag its inventory completeness check for review because that check depends on the source list. Rerun it if its prior inputs no longer cover the reviewed list.
- Carry the later milestones’ states and evidence through the sequence shift where their work and criteria still match. If a milestone was removed, retire it from the active sequence and preserve its history.
- If the changelog or definitions leave a mapping or its effect on an acceptance unclear, record the specific question for the PE before carrying that decision forward.

### Acceptance after reconciliation

When an adopted playbook change affects the basis of an acceptance, reconciliation sets `review-needed` and a short `review-reason` on the milestone’s `acceptance-ref`. The flag concerns that decision’s applicability to this milestone today. Preserve the original acceptance status, declared workflow state, revision, scope and evidence. Show **Needs review** as the primary badge for the affected scope, with the previous decision alongside it. Keep the flag across reconciliations until there is a recorded disposition.

A renumbering with equivalent scope and criteria carries the acceptance forward. An added criterion, a changed input used by the decision, or an uncertain mapping prompts review of the affected scope. Recheck just that portion when the impact can be isolated. Ask for a full milestone review when the change affects the whole basis or its impact cannot be bounded. The PE may confirm the earlier decision still applies or record a revised decision with its scope and evidence. A passing validation supplies evidence for that disposition.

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

Keep authoritative issues, RFIs and punch items in their existing registers. MEP projects currently keep RFIs and Issues in the EDR. Controls projects use the PER. Larger projects may use both with explicitly recorded authority and originating record references. The manifest carries enough observed information to display and navigate them. Free-text follow-up is grounded in those records and their source revisions.

For each workflow node, count distinct open attention items with a matching association. Count blocking items once, and count other incomplete items separately. If duplicate associations classify one item as both blocking and incomplete for the same purpose, blocking takes precedence and the consumer reports the discrepancy. A concern can be blocking for one purpose and incomplete for another. Show that qualification when present.

A badge can read `1 blocking · 1 incomplete`. Unknown dispositions stay visible as unclassified items. Project totals deduplicate originating records across nodes. Node totals use direct associations in this draft; hierarchy rollups require an explicit selection of scope. Unavailable or incompletely observed registers need a coverage indicator, even if the last observed count is zero.

Clicking a validation or attention badge gives the AI agent the human-readable name, scope, source references, observation time and available output needed to investigate. Sensitive project records stay in approved project storage.

## Storyboard for the synthetic example

The XML is illustrative throughout. Referenced project files, people, results and approvals are fictional and are not supplied as real evidence.

The storyboard shows Source and Scope Intake and its milestone as Needs Review after simulated new information, retaining their previous Accepted decisions. Engineering Inventory and Reconciliation and its two milestones are Accepted. Design Coordination (Demo) is Validated, with two Not Run milestones. The inventory playbook and its milestones are explicitly Impacted by the simulated scope change. The separate demonstration playbook retains its recorded progress color. The configured checks have no results yet, and the open-item list is empty. The charter, source inventory, playbook outlines and framework versions are synthetic.

PER scope/WP dashboards can be opened through evidence references in this draft. A full structured export of their progress columns and relationships is a subsequent extension once the card behavior is reviewed.

## Reconciliation and archiving

The local reconciliation pilot reads registered files and records what it successfully observed. Assessed reconciliation outputs must also publish What changed and What may be impacted synopses, including unconfirmed effects and the distinction between changed calculations and selections confirmed suitable. Follow the [reconciliation procedure](project-state-reconciliation.md) for the current adapter coverage and future synopsis implementation. It preserves explicit decisions, identifies differences, refreshes supported observations and records uncertainties. Conflicting declarations remain available for review. An unavailable source keeps its last observation time and availability status visible.

A current snapshot records the project condition. An issued archive preserves that condition at its cutoff. A baseline is a separately authorized configuration reference; package creation alone establishes no baseline.

The complete Project Status Log continues under [P17](project-status-log-standard.md). The manifest's short history provides dashboard context. Include both the complete log and the frozen state manifest when issuing a project archive under the applicable archive contract, alongside the evidence or documented external retention needed to interpret that state.

The archive's file inventory and checksums establish package integrity. The Project State Manifest describes the observed engineering and management context at the cutoff. Include the XML as an inventoried archive file. Record discrepancy dispositions before claiming the archive has a reconciled state.

## Open pilot questions

- Which status and label combinations are most useful on the first controls cards?
- Which real validation outputs can be consumed directly with minimal mapping?
- Which source changes can reliably flag a targeted check for review?
- How should purpose-qualified blockers and incomplete source coverage appear visually?

Manual local reconciliation is implemented. Scheduled reconciliation and production project migrations remain subject to project-specific setup.


## Individual step dispositions — compatible v0.1 addition

Follow [Playbook step guidance and dispositions](playbook-step-dispositions.md). A workflow node can contain optional `steps` with local `step` IDs, optional readable names, `active` flags, a constrained step `state`, a short `result`, scoped `change` and appropriate evidence references. Step states are Not Run, In Progress, Needs Review, Verified and Not Applicable. Missing state is unrecorded. Results are limited to 160 characters. Several steps can be active; no single current-step pointer or sequence-based completion is imposed.

Steps remain inside their playbook/process and do not become donut nodes. The definition supplies instruction and satisfaction criteria; project XML supplies dispositions. Metadata joins by local ID against the pinned definition. IDs are unique within each node, not globally. Keep earlier definitions, changelog mappings and prior manifest revisions when a step changes. An optional change flag preserves previous verification while showing New Info or Impacted. Step verification never grants human milestone acceptance. Financial-step results stored in engineering projects remain success/failure only.

The existing namespace/schema-version remains 0.1 for this additive pilot extension. Old manifests still validate with the updated schema. Validators using an older XSD need the updated file to accept steps. The [synthetic step example](../examples/project-state/step-dispositions.xml) illustrates the new fields without actual project data.
