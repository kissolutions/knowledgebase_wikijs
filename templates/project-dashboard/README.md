# Project Dashboard template

Version **0.3**, 2026-12-03, using the backwards-compatible v0.1 schema additions. The Project Dashboard renders projects using the core [Project State Manifest schema](../../schemas/project-state/project-state-v0.1.xsd). It supports each project's declared domains and workflow.

Open [PROJECT_DASHBOARD_TEMPLATE.html](PROJECT_DASHBOARD_TEMPLATE.html) as the initial dashboard. Instantiate [PROJECT_STATE_MANIFEST_TEMPLATE.xml](PROJECT_STATE_MANIFEST_TEMPLATE.xml) in approved project storage as `project-state.xml`, replace its project identity and generated-at timestamp, and add the project's actual dependencies, template version observations, workflow and evidence. The starter leaves unobserved information empty. Populate workflow nodes in display order, with explicit `supports` links from playbooks to their milestones.

## Generate a project dashboard

Run from the knowledgebase_wikijs repository root with Python 3.

```sh
python scripts/render_project_dashboard.py /path/to/project-state.xml /path/to/project-dashboard.html
```

The renderer uses Python's standard library for XML and HTML generation. Open the generated HTML in a browser. It contains its styles and interactions and works as a standalone local file. Regenerate it after changing the manifest. The output is a snapshot of those inputs.

Optional inputs provide the full charter and step descriptions.

```sh
python scripts/render_project_dashboard.py /path/to/project-state.xml /path/to/project-dashboard.html --edr /path/to/charter.csv --playbooks /path/to/playbook-steps.json
```

The charter accepts a label/value CSV or an EDR workbook with a Charter tab. Custom project labels and sections are rendered from the supplied populated rows. Workbook input requires `openpyxl`. The step JSON maps each playbook's exact `definition` URI to an ordered array of objects with `id`, `title`, `description`, `output` and `satisfied_by`. Missing step summaries display as unavailable. Follow the [synthetic inputs](../../examples/project-state/) for their file shapes.

The template's schema location is relative to its location in this repository. When moving the XML, update `xsi:schemaLocation` to the schema's actual location if using a validating editor. The renderer requires the v0.1 namespace and schema-version. Validate inputs against the XSD before issuing a dashboard.

## Display behavior

The Info Bar shows project identity. The Playbook Bar groups milestone status dots under each playbook. Its WORKFLOW button returns to the Framework overview and clockwise progress donut. The sidebar opens the charter, framework and workflow details.

Not Run uses the default track color. First Run and In Progress use a bright green center band. Validated fills the segment bright green and Accepted fills it darker green. Needs Review has a yellow badge and muted yellow outer strip. Impacted has an orange badge and muted orange outer strip. New Info uses cyan. The outer strips blend 70% of their badge color with 30% light neutral (#EDF1F5), retaining brightness with reduced saturation. Center strips preserve the recorded progress under these dispositions.

An impact assessment records New Info where project data first changes and Impacted on potentially affected work. Independent scopes keep their recorded progress color. Add the node's optional `change` element with its status and reason to show that assessment.

A review flag on an acceptance reference displays Needs Review with the previous decision and reason in its detail view. Record scoped review flags and their dispositions in the manifest. Apply the [manifest rules](../../governance-and-doctrine/project-state-manifest-draft.md) when reconciling evidence and decisions.

The current dashboard displays project identity, charter, template version comparisons, aggregate open-item counts, workflow states and supplied playbook steps. Other schema sections remain available in the manifest for further investigation. The [local reconciliation pilot](../../governance-and-doctrine/project-state-reconciliation.md) observes registered files, reads the EDR charter and regenerates this dashboard. Domain/register adapters and scheduling remain future work.

## Storyboard

The [controls storyboard](../../examples/project-state/project-dashboard.html) demonstrates review flags, scoped impact markings, accepted milestones and an independent validated sample playbook. Its project records and Design Coordination playbook are synthetic. Start real projects from the blank template and their adopted domain playbooks.

Keep client data and generated project dashboards in approved project storage.

Register the Engineering Data Register (EDR, formerly OIL) in Sources and set the project header’s `charter-source-ref` to its ID. The renderer then reads the registered Charter without a command-line override. Existing OIL filenames and the legacy `--oil` option are supported.


Step details now display XML step state, Active now, short result and scoped change flags. Selecting a step shows satisfaction criteria and recorded context. IDs join project dispositions to the pinned definition; metadata without IDs retains its descriptions with no guessed states. Unrecorded steps show Not recorded, and unmapped XML records remain visible with a mapping-review prompt. Multiple active steps are supported and do not change the donut. See the [core directive](../../governance-and-doctrine/playbook-step-dispositions.md) and [synthetic step dashboard](../../examples/project-state/step-dashboard.html).
