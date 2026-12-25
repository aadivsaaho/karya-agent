# Integration review: Day 1

## Evidence and boundaries

- The prior [planner and Prism live smoke](https://github.com/aadivsaaho/karya-agent/actions/runs/51714550388) verified synthetic provider wiring and a real approved local artifact.
- The prior [voice smoke](https://github.com/aadivsaaho/karya-agent/actions/runs/51737193892) verified three controlled synthetic round trips; [browser CI](https://github.com/aadivsaaho/karya-agent/actions/runs/51736849385) verified the voice-enabled UI with mocked providers.
- An owner-operated, three-example Saaras v4 REST check (explicit English, Hindi and Telugu, code-mix mode) was reported as one English pass and two partial passes. Technical vocabulary and critical constraints needed review. Results are qualitative owner reports, not independently captured transcripts or end-to-end app microphone tests. Personal recordings and transcripts are not repository fixtures.
- These checks do not establish general accent accuracy, semantic correctness, calibrated probabilities, or production readiness.

## What this change does

The existing 105B /v2 chat adapter requests strict structured JSON and checks the candidate envelope, field set, token finish reason, allowed local tool types and numerical bounds. Prism /v2/systemone supplies typed per-option opinions rather than a measured success probability; the human approval gate remains mandatory. Bulbul v3 speaks bounded summaries and cached replays do not spend another call.

Saaras v4 now requests word timings and optionally accepts up to 12 short user-entered vocabulary hints in one multipart JSON-list field. Do not bias quantities, dates or negations. Word timing is not confidence; auto-detect language probability is only a language signal. The editable transcript requires explicit review of critical details before planning, resets review on text edits, and records client-declared reviewed voice provenance in the plan ledger. A changed goal cannot silently approve an earlier route. No extra provider call is required. No raw voice, timing data or keyterm list is persisted server-side.

## Acceptance matrix

| Layer | Fixture/measurement | Required result |
|---|---|---|
| Speech request | English, Hindi, Telugu; auto-detection; optional vocab; invalid hints | One request per opt-in transcription, valid JSON-list field; invalid input rejected before provider call |
| Speech response | Valid and malformed word timing; language score | Keep valid transcript; omit malformed timing; no per-word confidence claims |
| Review | Changed numbers; missing quantities; editable intent | Block voice-origin plan until user confirms; edits reset confirmation; stale route cannot execute |
| Planning | Structured JSON, malformed/truncated provider responses, allowed tools | Reject unsafe or invalid candidates; no action |
| Independent review | Valid Prism, transport error, unexpected response | Label true review/fallback; no false calibrated probability |
| Execution | Explicit approval, forced demo failure, second route, duplicate attempt | Verified file only after approval; fresh approval for recovery; artifact hash and chain verify |
| Speech output | Explicit request, cached replay, failure | Bounded result summary; replay zero calls; preserve text fallback |
| UI | Mobile and desktop widths, local demo, simulated live paths | No overflow, visible provenance, validation, download, reload |

Future measurements: report critical-constraint preservation by field, exact utterance/intent comparison on consented representative samples, false-confirmation rate, task completion and verified artifact quality, P50/P95 latency, and actual provider usage. Do not claim improvement in real speech recognition without repeatable authorized evaluation.

References: [Saaras REST](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe), [keyterms](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/how-to/keyterms), [105B structured output](https://docs.sarvam.ai/api/token-factory/chat-completions), [V2 API](https://docs.sarvam.ai/api-reference/chat/chat-completions-v2), [Prism Decisions](https://docs.sarvam.ai/api/token-factory/decisions-api), [Bulbul REST](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/rest-api).
