# Day 4 execution quality — local candidate, not deployed

## What we learned from public competitors
- Kal Pakka: a focused dependency-blocker story and reported quantified synthetic evaluations; their README says actual phone calls are not placed.
- Kal Nahi: strong, narrow output (reply to a letter) with source locations and deadline fidelity; their public article separates invented tests from real-life use.
- Asset Saathi: clearly defined business maintenance workflow; TaskSaarthi: voice-to-task, document-to-task and follow-up concept. Their published descriptions are not independent performance evidence.

KARYA should compete on a different, end-to-end outcome: spoken or typed postponed digital work -> independently usable draft -> explicit approval -> file integrity -> one grounded next action -> optional progress and blocker recovery. Do not add features merely for points. No additional model provider; keep the existing Sarvam-only backend, and use local deterministic helpers when no AI is necessary.

## Change in this candidate
- Existing generic Momentum prompt is replaced with a bounded, verbatim first action from the user's approved artifact where a clearly marked action or open checklist item exists.
- Recognizes English, Telugu and Hindi action headings; plain-text display only, no external execution. Long, malformed or ungrounded snippets are not treated as actions. A draft email gets a review step without polluting its body or claiming it has been sent.
- Each blocker produces a short adjustment anchored to that same approved action; missing facts remain unknown.
- Optional opt-in progress tracking is discoverable in the guided experience, collapsed by default. Still no background measurement, no goal/audio retained in measurement, and no claim of external completion from file hashes or self-report.
- Planner prompts for complete outputs and one smallest actionable step without increasing max tokens or invoking another model. Provider obedience will require separately authorized live testing; no test output here is a live provider result.

## Release acceptance
- Unit tests for first action, script variants, blocker categories, file provenance, malformed inputs, test fixture isolation, and the existing semantic/approval safeguards.
- Mobile and desktop guided runs: result, local tracking opt-in, report, clear, reset, no horizontal overflow; no-provider public smoke tests; no public deployment without owner review.
- A fresh first-time user should be able to identify the supported task, type or speak, review the result, download or copy it, and begin a real next step without coaching. Record success/assistance, time, errors and actual usefulness individually. Do not infer that prior user's first-use test succeeded after redesign.
- Use docs/HUMAN_PILOT.md to compare with an ordinary blank note on matched tasks; report observed vs self-reported evidence separately.

## Language continuity and contextual guidance (second pass)
- Native or Roman Telugu/Hindi interface chrome follows the learner through Tell us, Choose, Review and Result, and English restores the default. Preference is tab-local and survives reload. Generated drafts, input and verification hashes are never changed by interface translation; result language is separately selectable in live mode.
- Concise, optional inline questions are selected locally from recognized task types; at most two appear below the existing input, and they disappear when known details cover the cues. They never block, never send data to an AI, and do not ask for personally identifying details. This is a deterministic hint system, not semantic verification: complex or unusual prompts can still need human review.
- The Sarvam planner candidate adds task-specialist perspective, context awareness and professional complete outputs while retaining the existing constraints and token limit. It has not been independently verified with new live requests; local mocked tests do not demonstrate improved provider quality.
