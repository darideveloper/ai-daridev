# Glossary

Audience: anyone meeting a daridev term for the first time.
Last verified: 2026-12-09

| Term | Meaning |
|---|---|
| **ADR** | A short decision record in `docs/decisions/NNNN-<slug>.md`, written by `archive` on approval. |
| **Brief** | The plan header: `Problem`, `Done when`, out of scope, touched files. At most 10 lines above `Steps`. |
| **Card** | The Odoo task that carries the plan, the tracking subtasks and the evidence gallery. Optional; a light run has no card. |
| **Carded** | A run that uses a card: plan → pair → archive, with or without review. |
| **Done when** | The outcome the review probes. One bullet per surface; it is not a checklist. |
| **Evidence gallery** | The `Evidence` section on the card: one label and image per visual step (a non-visual step gets one code line; a waived visual step its `waived:` line). |
| **Full** | The complete path: plan → pair → review → archive, for delegated or risky work. |
| **Gate** | A stop for your approval. Two per work item: the plan and the close. `step` pace adds one per step. |
| **Green dot** | `state=03_approved` with the stage untouched, set by `pair` at its close. It means built and approved, not reviewed. |
| **Light** | A run with no card: a one-liner plan, pair, archive. Odoo off. |
| **Pace** | How `pair` runs: `run` (default), `step` (a yes after each step; `stage` also stages it), `batch` (agent steps first, then manual ones). |
| **Session mode** | Whether this session writes cards: `Odoo: on` or `Odoo: off`, printed first by every phase. |
| **Slug** | The kebab-case name under `daridev: card/<slug>`; it links the branch, the card and the log. |
| **Step** | One action in `Steps`, with an owner (`[agent]` or `[you]`), a check and its files. A visual step carries a `visual: yes` marking. |
| **Validated column** | The `odoo_stage_done` stage. Only `review` moves a card there; the column proves someone else looked. |
| **Worktree** | A sibling checkout named `<repo>-<user>-<slug>` on `feat/<user>/<slug>`, so the step work does not disturb the canonical checkout. |
| **`[you]`** | A step only you can do. `pair` hands it over with the exact command, files and check; it never implements it. |
