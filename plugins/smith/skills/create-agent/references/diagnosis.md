# Diagnose an existing agent

Map each symptom to the layer that failed, then rework the step of `SKILL.md` it names. A row whose basis is `source` is a failure mode the source report recorded. A row whose basis is `inference` surfaced in this skill's functional tests and carries no source measurement.

| Symptom | Failed layer | Fix | Basis |
| --- | --- | --- | --- |
| Declares done early, or leaves features half-built | Verification (step 8) | Start every unit at not-done, let a green gate alone flip status, add an end-to-end check | source |
| A verifier agent passes work that fails | Verification (step 8) | Run the checks outside the worker, and hand the reviewer the diff and the gate's output, never the worker's report | source |
| Edits or deletes tests to pass | Mechanism (step 11) | Write-protect the checks and leave status as the one field a worker can write | source |
| Parallel output that fails to fit together | Write coherence (steps 4, 5) | Return to one writer, or freeze the contracts and give each unit its own check | source |
| Reviewer and writer cycle without converging | Verification and escalation (steps 8, 9) | Route findings through the writer as advice, cap the rounds, raise a stuck event | source |
| Token spend runs away | Context (step 6) | Move exploration into subagents, truncate tool output, enforce the per-task budget | source |
| Forgets instructions on a long run | Durable state (step 7) | Move them from the conversation into files read at session start | source |
| Guesses through an ambiguous spec | Escalation (step 9) | Add the trigger outside the executor and batch the questions before execution | source |
| Many agents with the throughput of two or three | Shape (steps 3, 5) | Replace locks and flat self-coordination with planners above workers that never coordinate with each other | source |
| Passes its benchmark and fails in use | Measures (step 12) | Add a held-out check stronger than the one it ran against | source |
| Spec and code drift apart | Durable state (step 7) | Let the owner alone edit the spec, and resync it at each merge | source |
| Reports done while some checks never ran | Verification (step 8) | Have the gate list every check it expects and fail on any that is missing or ran zero cases | inference |
| Writes outside its paths despite a hook | Mechanism (step 11) | Add the check after the fact: a diff against owned paths, a hash of each protected file | inference |
| Parallel checks fail at random | Shape (step 5) | Give each unit its own runtime resources: database, port, cache | inference |

Where the fix is a rule that must hold, a prompt edit alone leaves the failure in place. Bind it to a mechanism.
