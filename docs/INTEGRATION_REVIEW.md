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


## Follow-up: human critical-detail review

Owner-operated retests in three languages produced a full English script match, while some Hindi and Telugu returned details differed from the intended script. The owner noted possible differences in actual spoken wording; these observations cannot isolate speech recognition error or measure hint effectiveness. Personal audio and verbatim transcripts are excluded from this repository.

The voice review now requires explicit human decisions for five categories: quantities, time, budget, context/uncertainty and requested outputs. Each is either reviewed and accurate (including facts explicitly marked unknown in the goal) or not relevant. Unresolved or correction-needed categories block planning before an API attempt. Every goal edit resets all five categories. The final confirmation and five category statuses are validated by the server and included in the hash-chained audit as client-declared review evidence, not automatic accuracy verification. Changes to review statuses or the goal require a new matching plan before execution; reload preserves review provenance. The microphone limit is explicitly flagged when reached to help the user identify a potentially clipped ending.

Synthetic English, Hindi and Telugu fixtures cover unknown facts, missing/invalid review statuses, no-call rejection, edited-goal reset, prior-plan protection and reload. These safeguards reduce unreviewed intent errors but do not improve or certify the underlying speech model, and cannot determine which facts were actually spoken.

## Day 2 follow-up: planner reliability and decision math

- December 26 live planning returned schema-valid placeholders; syntactic/structural success was not semantic success. The later single approved validation attempt failed safely. These observations do not establish the root cause.
- Sarvam's [V2 reference](https://docs.sarvam.ai/api-reference/chat/chat-completions-v2) documents JSON object mode; its [V2 migration guide](https://docs.sarvam.ai/api/token-factory/migrations/from-openrouter/chat-completion) explicitly documents the string `none` to disable reasoning on 105B. The adapter now requests those documented parameters; temperature and max_tokens remain 0.2 and 2200. Switching both is a compatibility/quality hypothesis, not a controlled causal experiment or confirmed live fix.
- JSON object mode constrains syntax, not exact fields or meaning. Independent strict checks reject duplicate JSON keys, unexpected structure/fields, non-finite or out-of-bounds numbers, placeholder-only and duplicate candidates, truncation, filtering, refusals and unexpected tool calls before a run can be created. The API never executes a route.
- Failure diagnostics distinguish transport, HTTP, envelope, token cap, filtering, refusal/tool calls, invalid JSON/schema, and draft quality. They retain allowlisted categories, HTTP status, recognized UUID-style completion/request IDs, and bounded token counts when available. No raw model content, reasoning, key, error message, or user data is exposed. No automatic retry was added.
- Decision utility is `p × benefit − 0.025 × minutes − 0.45 × risk`. The two-step lookahead adds `0.85 × (1−p) × max(0, best remaining immediate utility)`. It is a simplified expected-utility decision tree with subjective estimates, not true adversarial multi-player game theory or a promise of goal completion. Risk is a score, not an observed event probability. Positive fallback utility is optional, and all routes require human approval. Recovery re-evaluates only unattempted routes at a one-step horizon; a nonpositive recovery remains available for human inspection, not automatic execution.
- Stress scenarios include simultaneous up/down and individual ±0.15 probability perturbations, deduplicated if clipped; rank uses unrounded utility and regret. These are scenario tests, not statistical confidence. File-write success counts no longer feed estimated usefulness: actual storage integrity cannot measure semantic outcome quality. Local file reliability is displayed separately, and no real-world semantic learning is claimed.
- Offline regression fixtures verify request parameters, exact plan schema and multilingual text normalization, redacted diagnostics, no execution after invalid output, expected-utility arithmetic, risk monotonicity, fallback and output hash. The prior 120-case synthetic benchmark is unchanged; actual planner quality remains unverified pending fresh consent for one bounded live test.

### Follow-up: exact field diagnosis and simpler structural constraints

The [one approved JSON-object live validation](https://github.com/aadivsaaho/karya-agent/actions/runs/51917068602) stopped normally with 356 output tokens and zero reasoning tokens. Its response was parsable but did not match the candidate contract. The prior generic invalid_schema diagnostic did not identify the exact field; the original response is not recoverable from our logs. No retry was made. The [V2 reference](https://docs.sarvam.ai/api-reference/chat/chat-completions-v2) establishes that JSON object mode does not constrain schema. We now use a simpler strict schema with types and required fields, but enforce the exact count, numeric and text length bounds locally; the prompt includes a fully populated unrelated example and forbids copying it. Field diagnostics are fixed allowlisted paths and reason codes, never values or arbitrary names. Exact semantic success remains unproven until a separately authorized live call meets the synthetic quality oracle.

### Cross-product integration audit (no additional API calls)

- [Prism Decisions](https://docs.sarvam.ai/api/token-factory/decisions-api): the existing typed noul questions already bundle goal-fit and essential missing-context judgments in one POST; those answers estimate yes/no for the specific question, not the actual completion of the user's goal. Keep one optional request, label unreviewed fallback honestly; use explicit human approval.
- [Saaras keyterms](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/how-to/keyterms), [language codes](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/how-to/specify-language-codes), [timestamps](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/how-to/word-level-timestamps): existing v4 multipart JSON-list keyterms, explicit language when known, codemix and word timings match the documented approach. Keep editable review, no word-confidence claim, no speculative personal voice retests.
- [Bulbul models](https://docs.sarvam.ai/api/api-guides-tutorials/models/bulbul): v3 speaker shubh and explicit language remain valid; v4-flash requires different persona IDs. Preserve the tested v3 integration rather than changing a working model without consented regression measurements.
- Shared transport handling now classifies HTTP failures and bounded responses for planner, Prism and speech, including malformed JSON, transport timeout, provider overload and quota. Preserve the one-request-per-opt-in behavior and daily attempt caps; no automatic credit-consuming retry, no raw error messages or user data. Client-side TTS replay does not consume another request. Actual latency/quality across real multilingual samples still requires consented measurement, not claims from documentation.

### Review effort versus activity duration

The planner schema and prompt distinguish estimated human review/preparation effort (minutes) from the event duration contained in a draft. For a fixed 45-minute agenda, changing only the review/preparation estimate from 3 to 45 minutes reverses the recommendation; both numeric values are structurally valid. The regression fixture exposes this sensitivity; a prompt clarification and matching UI label reduce ambiguity without imposing an unsupported duration heuristic. This is not a diagnosed cause of the previous invalid schema response. The one-call oracle explicitly selects an agenda and verifies a narrow content contract and artifact integrity, not the model’s recommendation or calibrated ranking.
