# Visualise and edit

Keep Markdown instructions and referenced scripts authoritative. Read them, then generate a Mermaid flowchart of the important operations, decisions, dependencies, scripts, gates and outputs. Link each node through a companion table to its source file and section. Script nodes need clickable links to the actual scripts when present, not just the instructions mentioning them. Open the relevant files before claiming a script is absent or executable, and check local links resolve. Use simple node IDs and quote labels. Do not upload private sources to an external renderer without authorization.

Represent required order as sequence edges, conditions as labelled branches and data dependencies distinctly in labels or a separate view. Do not infer parallel execution from missing ordering. Mark inference and unresolved branches. Show open-ended agent work as one flexible task rather than pretending to reveal every reasoning step.

Example, illustrative rather than a universal pipeline:

```mermaid
flowchart LR
    input["Read inputs"] --> task["Agent task: choose approach"]
    task --> check["Run check.py"]
    check --> decision{"Checks pass?"}
    decision -- "No; retry within stated limit" --> task
    decision -- "Yes" --> approve{"Human approval"}
    approve -- "Reject" --> stop["Stop"]
    approve -- "Approve" --> output["Export"]
```

For each significant gate state whether it is instruction only, checked afterward, or enforced by a named operation. An approval-before-publishing instruction becomes an enforced boundary only if the protected operation checks approval for the exact artifact/version and cannot be bypassed through another exposed tool. Changes after approval invalidate approval for the changed artifact.

On a conversational edit such as "move approval before export", edit the authoritative source within authorization, reload it and regenerate the view. Report changed source locations. Do not keep an independently editable graph or introduce a graph compiler. A saved diagram is a snapshot: identify its source version and regenerate after changes rather than implying it remains live.

When attaching coverage or an execution overlay, cite actual cases/tool events and their source version. Distinguish intended, observed, unknown and failed. Missing telemetry is unknown, not proof a step was skipped. Validation of schema or gating establishes only that narrow property; it does not establish the truth or overall quality of generated content.
