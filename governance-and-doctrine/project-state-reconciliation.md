# Project State reconciliation v0.1

Status — implementation pilot. Applies to projects adopting the Project State Manifest.

The **Engineering Data Register (EDR)** is MEP design’s current counterpart to the controls Project Engineering Register (PER). It holds the project charter, extracted engineering data, RFIs and Issues for the small-project workflow. Existing OIL workbooks are legacy EDR instances. Adoption can register an existing workbook at its current filename. The PER retains its Project Engineering Register name and role.

Future-build note — larger projects may use both an EDR and a PER when scope, equipment and coordination records become harder to manage together. Register each actual file and identify which register owns each record. Shared summaries need originating file and record IDs to avoid double counting. Introduce the split when project scale warrants it. The current small MEP workflow relies on an accurate equipment schedule as its engineering basis.

## Charter authority

Keep the full charter and engineering tables in the EDR. Register its path, revision and content fingerprint under Sources. Set the header project's optional `charter-source-ref` to that source ID. The dashboard reads the Charter tab from that workbook when generated. A label/value CSV export can supply the same view.

Read project information from the Charter page, including project-specific labels and custom sections. Preserve their wording and values in the dashboard view. Read the populated label/value rows without requiring a fixed field catalog for each project. Engineering tables and the full charter remain in Excel.

The manifest keeps basic project identity and a reference to the EDR. Resolve a conflict between those identity fields and the EDR explicitly. The current adapter renders the supplied charter and observes file changes. Automatic identity-field mapping awaits an agreed EDR layout.

The generated HTML is a derived snapshot containing displayed charter information. Regenerate it after an EDR update. Include the Excel workbook and the project's applicable evidence in a human handoff.

## Change impact assessment

When new information arrives, investigate from the initial playbook to locate where project data first changes. An agent or PE compares the changed data with other work's inputs, assumptions, outputs and validation evidence. Record New Info on the origin scope and Impacted with a short reason on each potentially affected scope. Uncertain impact remains explicit for inquiry. Independent scopes keep their recorded progress.

Use the node's optional `change` element for the active New Info or Impacted disposition. Its status overlays the recorded workflow state and preserves previous acceptance evidence. Needs Review denotes work explicitly awaiting review. Resolve each change with a recorded disposition and remove its active change element when addressed. The local file adapter reports file-level review prompts. Semantic New Info and Impacted assignments require the impact assessment.

## Published change and impact synopsis

Each assessed reconciliation must publish a human-readable **What changed** synopsis and a **What may be impacted** synopsis in its saved reconciliation output and dashboard. Include potential effects while they are still unconfirmed. Associate the assessment with its source revisions, date and available evidence. Missing impact knowledge remains explicit.

What changed describes the observed data difference and its source. A file fingerprint change establishes that content differs. An engineering synopsis identifies the changed values, assumptions or scope when that comparison has been performed.

What may be impacted explains the possible consequences at the affected work-product or decision level. State which effects are confirmed, possible, checked and unaffected, or still unknown. A changed calculation and an unchanged device selection can coexist. For example, an updated load can require recalculation while the selected equipment remains suitable after its capacity is checked. Record an untested equipment selection as potentially affected until that check supplies a basis.

Publish the reason, affected scope and useful next validation or PE question for each potential impact. Findings can identify a calculation requiring a rerun while retaining a supported equipment selection. New Info and Impacted dispositions follow those scoped assessments. Independent work keeps its recorded progress.

Preserve assessed synopses with the reconciliation event and its input revisions. A later observation must identify whether that assessment still applies, requires updating or has been superseded. The current local-file pilot publishes file-level observations and review prompts. Structured storage and dashboard presentation of the richer assessed synopsis remain adapter work.

## Official run closeout

At the end of every official playbook run or rerun, save the changed work products, then update the affected workflow states in the manifest. Capture the playbook definition/version, scope, actor and time where known. Add named validation results with the input revisions or fingerprints, run outputs and findings. Update affected milestone decisions only according to the decision authority and scope actually recorded.

Preserve historical acceptance entries. A changed basis adds a scoped review flag and reason. A later PE disposition or supported validation run can address that flag with evidence. Keep earlier review concerns visible until each has a disposition.

Then reconcile file observations, regenerate the dashboard, and update the P17 log with revisions, findings and next actions. Record interruption or failure if the run or reconciliation stops partway. Project work can continue with its unresolved findings visible.

## First source adapter

Run from the knowledgebase_wikijs repository root.

```sh
python scripts/reconcile_project_state.py /project/project-state.xml --dashboard /project/project-dashboard.html --playbooks /project/playbook-steps.json
```

Paths in Sources are relative to the manifest directory. Use `--project-root /project` when the manifest is stored elsewhere. Both commands resolve the registered EDR using that root. The standalone renderer can use `--edr` to override the charter file for a particular export. Legacy `--oil` is supported.

The reconciler observes each registered local file, records its SHA-256 and observation time, and marks unavailable files while retaining their last successful observations. It detects edits with an unchanged revision label. The first fingerprint establishes an observation baseline. Earlier content remains unknown.

Supply an official revision only when it has been identified from an authoritative record.

```sh
python scripts/reconcile_project_state.py /project/project-state.xml --revision edr=R04 --dashboard /project/project-dashboard.html
```

This ties the revision to the observed fingerprint through `revision-sha256`. Existing declared revisions retain their labels until confirmed. Content changed without a confirmed revision remains a finding across later reconciliations. The adapter consumes supplied revision labels. It has no universal revision parser for arbitrary workbooks, PDFs or filenames.

Evidence can record `revision` and optional `sha256` for the input used by a validation or acceptance. Changed sources flag directly linked validations and acceptance references for review. Exact differences against the recorded input also trigger review. A whole-file edit is a conservative review prompt for that linked evidence. A PE can determine that the edited worksheet or record is outside the affected scope and record that disposition.

The reconciler preserves declared workflow states, decisions, results and existing review flags. Unavailable sources produce coverage findings. Unknown or indirect impact needs inquiry. No transitive engineering invalidation is inferred from display order. The donut shows a muted outer strip for recorded Needs Review, Impacted or New Info dispositions. Its center retains the recorded progress. Later independent work keeps its color.

A local lock prevents overlapping reconciler runs. The script checks the manifest and successfully observed sources again before saving. It replaces each output atomically. If HTML saving fails after the manifest is saved, regenerate HTML from that saved manifest. A stale lock following abrupt process termination requires confirmation that the previous process has finished before removing it.

## Reconciliation result and coverage

The manifest's Reconciliation section records the latest check time, status, summary and findings. The dashboard shows these observations. `observed` describes a local-file check without outstanding findings from that adapter. Engineering acceptance and complete project reconciliation require their applicable evidence.

This first adapter covers local source availability, content fingerprints, supplied source revisions, EDR charter reading, direct evidence impact and dashboard regeneration. External service URLs require a local synchronized copy or an appropriate service adapter.

The next adapters should cover the following.

- EDR worksheet and record changes, to narrow whole-file review prompts. Render custom Charter rows directly.
- EDR and PER Issues, RFIs and applicable punch records, with distinct counts, originating file/record IDs and source coverage. Select the register actually used by the project.
- Workbook template versions and separate Starting, In use, Last reconciled and Domain version observations.
- Domain repository versions, adopted playbook definitions and changelog comparison.
- Validation outputs and explicit input/output relationships.
- Recent P17 history for dashboard inquiry.

Trigger reconciliation after official runs and review dispositions, on project resumption, after source/register updates, and before handoff or archive issuance. Manual invocation is implemented. File watching and scheduled invocation can use the same command when the project's access and hosting arrangements are known.

## Compatibility

The v0.1 XSD gains an optional workflow node `change` element and optional `project/@charter-source-ref`, `Evidence/@sha256` and `Source/@revision-sha256`. Existing v0.1 manifests continue to validate with the updated schema. Consumers using an earlier copy of the XSD need the updated schema before validating these attributes.

Only blank contracts, reusable code and synthetic tests belong in public framework storage.


## Step closeout and reconciliation

Apply [Playbook step guidance and dispositions](playbook-step-dispositions.md) on official runs. Record affected step states and short results, set active on actual execution and clear it when work stops. Preserve previous verified results under scoped New Info/Impacted flags. Reconcile definition/step changes using local IDs, names, purpose and changelog mappings; no positional state transfer is allowed. The local file observer preserves step records and does not infer step verification or propagate failure by display order. Semantic step reconciliation remains an agent/PE assessment. Keep detailed financial evidence in organizational storage and return only financial check success/failure to the engineering project.
