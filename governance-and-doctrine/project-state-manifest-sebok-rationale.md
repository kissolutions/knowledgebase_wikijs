# Project State Manifest — SEBoK design rationale

Reviewed 2026-12-02 against the SEBoK articles linked below. This is a documented tailoring argument for a draft design. Conformance to ISO, INCOSE guidance or contractual requirements requires a separately scoped assessment.

## Purpose and scope

The manifest is a proposed information product serving configuration status reporting, technical assessment and dashboard inquiry. It links the existing project records and their observations. Framework/domain dependencies and templates are enabling resources. Project deliverables describe the engineered system. Their identities and revisions need distinct context.

| Draft decision | Relevant SEBoK guidance | Tailoring applied here |
|---|---|---|
| Identity, dependencies, template origins and project versions | Configuration Identification addresses selected items, their identifiers, relationships and configuration information. | Identify relevant dependencies and templates and link project copies through source references. Choose the extent of configuration control according to project need. |
| Version comparisons and history | Configuration Status Accounting provides reporting about configuration information and its evolution. | Display Starting, Currently in use, Last reconciled and Domain version, with dates and provenance where known. The four fields are our dashboard design. |
| Sourced file observations and readable status | Information Management covers information assets and metadata used to retrieve and interpret project information. | Keep locators, revisions, availability and observation times. Link badges to the records needed for inquiry. |
| Changed inputs and review prompts | Project Assessment and Control connects monitoring with findings, analysis and action disposition. | Preserve the last validation result, explain the changed basis and flag a targeted review. Human disposition or a supported rerun resolves the concern. |
| Badge counts and flexible labels | Measurement ties indicators to stakeholder questions and understandable measures. | Define open/blocking counts and coverage explicitly. Labels such as Hail Mary provide attributed context; confidence measures need a separately defined basis. |
| Concurrent and iterative work | Configuration Management System describes a supporting system that adapts across development approaches and life-cycle stages. | Workflow relationships support navigation and impact inquiry. Record work that proceeds concurrently or returns to earlier activities. |
| Proportionate structure | Configuration Management Implementation calls for tailoring to context and balancing effort against benefit. | Begin with source references, simple outcomes and readable explanations. Add detail when a pilot demonstrates its usefulness. |

Sources for the mappings above are SEBoK's [Configuration Management](https://sebokwiki.org/wiki/Configuration_Management), [Information Management](https://sebokwiki.org/wiki/Information_Management), [Project Assessment and Control](https://sebokwiki.org/wiki/Assessment_and_Control), [Measurement](https://sebokwiki.org/wiki/Measurement), [Configuration Management System](https://sebokwiki.org/wiki/Configuration_Management_System), and [Configuration Management Implementation](https://sebokwiki.org/wiki/Configuration_Management_Implementation).

## Correction from the initial draft

The original three comparison fields captured origin and upstream observations. They left the applied project configuration ambiguous after an upgrade or a deliberate decision to retain an earlier template.

An optional `in-use` observation now identifies the version actually applied to the project. Populate it from an inspected project copy or adoption record. A newer upstream release prompts an applicability and impact review. Its discovery supplies no evidence of project adoption.

For the synthetic PER example, Starting is 1.2, Currently in use is 1.2, Last reconciled is 1.2 and Domain version is 1.4. The project workbook separately has revision R03. These distinctions answer different management questions without implying a migration requirement.

## Observations, approvals and baselines

A starting version records provenance. An archive preserves a snapshot. A formally designated baseline represents approved configuration information and needs its scope, authority and referenced evidence. The draft uses acceptance references and existing project baseline records to carry that context. See [Configuration Baselines](https://sebokwiki.org/wiki/Configuration_Baselines).

A Passed badge reports the stated check result within its recorded scope. Needs review describes a concern about its continued applicability. Acceptance requires its own evidence and authority. Source unavailability limits coverage and leaves uncertainty visible.

## Local choices and remaining evidence

XML, the Project State Manifest name, the mandatory knowledgebase_wikijs dependency, the comparison fields and the badge vocabulary are KIS design choices. SEBoK provides the management concepts used to assess them.

The schema and synthetic storyboard demonstrate representation and internal consistency. Pilot evidence still needs to show that a PE can interpret the badges correctly, identify affected work, trace decisions and reopen an archived project without the original conversation. The reusable dashboard renderer is implemented. Reconciliation scheduling and source adapters remain future work.
