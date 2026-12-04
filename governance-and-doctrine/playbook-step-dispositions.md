# Playbook step guidance and dispositions

Core directive, v0.1. Applies across domain packages. Playbooks must help a new designer understand both the intended action and its disposition in the actual project.

## Explain each distinct step

For each executable step, supply a locally unique readable ID, a concise action/title, a short description, expected output and what satisfies the step. Include how to recognize and verify work that already exists. Make decision authority and meaningful exceptions clear. Link specialist material when needed. Do not require recreating an existing satisfactory artifact merely because an instruction uses a creation verb.

The playbook definition owns these instructions and criteria. The project manifest owns observed project state. A dashboard presents them together. Keep lengthy engineering explanations in the playbook rather than copying them into the state manifest.

## Record the project disposition

For projects adopting the Project State Manifest, maintain `node/steps/step` records under the applicable playbook/process node. At the start or resumption of actual execution, set `active="true"` on the steps being worked. Record state, actor and observation time when known. Several steps may be active across parallel work. Activity describes execution now, not which detail panel is selected, the next planned step or overall completion.

On completion, interruption, failure or handoff, update the state and brief result and clear activity for work that has stopped. Save significant changes during a long run and close out affected steps after every official run. An interrupted step may remain In Progress with active false and a result such as “Paused; governing source unavailable.” Record failures in a short result with the appropriate review disposition; successful script execution alone does not verify an engineering outcome.

| Step state | Meaning |
| --- | --- |
| Not Run | Explicitly recorded as not performed for this scope/revision |
| In Progress | Work begun and not yet verified; active may be false while paused |
| Needs Review | A finding, failed attempt, uncertainty or decision requires review |
| Verified | The applicable satisfaction criteria were checked and met |
| Not Applicable | Deliberately excluded for this scope, with a brief reason and authority where needed |

An absent step/state is unrecorded, not evidence that the step was never run. Display “Not recorded” until assessed. Do not synthesize completion or force subsequent steps to fail from their sequence position. Keep milestone acceptance and human authority separate from step verification. Do not automatically recalculate playbook/milestone states from step counts.

Store a short `result` of at most 160 characters, preferably a few words. Examples: “Existing folder verified”, “New folder created and verified”, “Background setup partial”, “Financial startup verified.” State supplies the disposition badge; the result describes what happened. An evidence reference can link to appropriate project records, but only when permitted by the information boundary. Financial steps return success/failure only to engineering project storage: no fees, proposals, order numbers, payment-row references or financial source links.

Use the optional step `change` element for New Info or Impacted with a scoped reason. Preserve prior Verified state/result when new information puts its applicability under review. Review applies to the affected scope, not automatically to every later step. Keep previous manifest revisions and record the resolution before clearing a change flag.

## Keep identity stable enough to reconcile

Step IDs are local to their containing workflow node. S1 can appear in different playbooks. The dashboard matches XML step records to definition metadata by ID, never by array position. The metadata uses `id`, `title`, `description`, `output` and `satisfied_by`.

When a revision renames, inserts, deletes, moves or changes a step's purpose or criteria, record a concise old-to-new mapping in the playbook changelog. During reconciliation read that mapping and the definitions, carry equivalent work only with a supported basis, and flag uncertain/changed criteria for review. Do not attach an old disposition to a new meaning simply because its sequence number is the same. Retain unmapped records visibly for resolution. No GUID system is required.

## Presentation and adoption

Show the action and short description on the left of playbook details, with a state badge, Active now indicator and brief result. Selecting a step shows satisfaction criteria, expected output and recorded disposition/context. The existing playbook/milestone donut retains its scope; step activity does not add progress segments.

Apply this directive to new and revised domain playbooks and official run closeouts. Existing manifests without steps remain valid. Existing metadata without IDs continues to display descriptions but receives no guessed state binding. Record missing instruction/criteria or unmapped definitions explicitly rather than inventing them. Improve older playbooks as they are adopted or revised; this does not require a wholesale rewrite before project work can continue.
