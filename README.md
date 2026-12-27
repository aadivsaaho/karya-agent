# KARYA — Verifiable Strategic Execution

<img src="static/mark.svg" width="64" alt="KARYA strategic route mark">

An intelligent, approval-driven AI agent that turns human intentions into completed actions. Powered by Sarvam AI.

## Download / Try / Verify

- **Download the verified progress demo (66 seconds, 2.42 MB MP4):** [KARYA video](evidence/KARYA_Verified_Progress_Demo.mp4). On the GitHub file page, choose Download raw file if no player appears. Earlier genuine Saaras and local browser captures, latest main-branch browser screenshot, and actual live proof results. The recorded local workflow is deterministic, not a live model response. Public hosting and natural human-accent validation are deferred.
- **Browser-readable proof sequence:** (1) enter a reviewed goal and compare strategies; (2) open a route and inspect its exact proposed Markdown, then approve; (3) download the generated artifact from the receipt; (4) inspect the byte count, SHA-256 and approval→verification audit. A verified file is not evidence that a real-world goal is complete. The 24-person/60-minute live Telugu result below is distinct from the deterministic demo.
- **Browser and local verification:** Runtime merge `f910772` passed 77 automated checks, the synthetic benchmark, mobile and desktop browser tests, approval, file creation/download and deterministic no-key demo isolation. The browser live-provider path used mocks. Public commit `39a2662` subsequently added the approved video and documentation; it did not change runtime code. [Public CI result](https://github.com/aadivsaaho/karya-agent/actions/runs/51943521272).
- **Actual planner:** One authorized live Sarvam 105B request through the reviewed HTTP route generated five Telugu activities totaling 60 minutes and a preparation checklist for a non-fixture Tuesday workshop with 24 participants. The reviewed facts were carried locally, unapproved execution was rejected, and Markdown created after explicit synthetic test approval passed byte-for-byte readback and an independent hash-chain check. This is separate from the mocked browser path. [Live result](https://github.com/aadivsaaho/karya-agent/actions/runs/51940191603).
- **Actual speech pipeline:** Three separate controlled synthetic Bulbul → Saaras → 105B runs each finished with an approved verified file: [Hindi](https://github.com/aadivsaaho/karya-agent/actions/runs/51933544044), [Telugu](https://github.com/aadivsaaho/karya-agent/actions/runs/51935651530), [English](https://github.com/aadivsaaho/karya-agent/actions/runs/51935885477). These are not natural-speaker accuracy measurements.
- **Evidence details:** [Latest integration review](docs/INTEGRATION_REVIEW.md#latest-main-verification-and-accepted-dynamic-live-route) explains these evidence boundaries and earlier failures. The linked GitHub run pages show their status; step logs can require sign-in. No external-action or human-productivity claim is made.

- **Try:** from the checkout, run `KARYA_DATA="$(mktemp -d)" python server.py` and open http://127.0.0.1:8765 on the same device. Choose **Local Demo → Workshop example → Explore strategies → 45-minute workshop agenda → Approve & create local artifact → Download artifact**. No API key or credits are needed. The temporary directory isolates the demonstration from previous runs.
- **Inspect the actual result:** [Read the generated agenda](evidence/KARYA_Local_Demo_Agenda.md) and [matching audit export](evidence/KARYA_Local_Demo_Audit.json). Both files were downloaded from one explicitly approved fictional Local Demo run on a mobile viewport: 15 beginners, free access, 45 minutes (5 + 10 + 20 + 10), venue explicitly unconfirmed. This is deterministic, not a live Sarvam response or proof that the workshop took place. The audit contains planned → approved → verified events and a matching SHA-256 receipt. Optional self-contained check: `python verify_audit.py evidence/KARYA_Local_Demo_Audit.json --artifact evidence/KARYA_Local_Demo_Agenda.md` (not externally anchored).
- **Try recovery separately:** start a new workshop plan, inject the labeled demo failure on the agenda route, then review and approve the readiness checklist. The failed route remains unavailable; only the current recovery recommendation is highlighted. The checklist is a separate useful artifact, not the agenda. A completed run has no actionable routes.
- **Verify:** [Day 2 browser and download tests](https://github.com/aadivsaaho/karya-agent/actions/runs/51895627609) validated synthetic Local Demo output and recovery. Earlier [live Sarvam 105B + Prism smoke](https://github.com/aadivsaaho/karya-agent/actions/runs/51714550388) returned valid candidate strategies, independent review, and a real approved local file with matching audit. [Browser proof](https://github.com/aadivsaaho/karya-agent/actions/runs/51736849385) tested the voice-enabled design and consent flow. [Live synthetic voice smoke](https://github.com/aadivsaaho/karya-agent/actions/runs/51737193892) verified three controlled Bulbul-to-Saaras round trips. See [latest Day 1 browser CI](https://github.com/aadivsaaho/karya-agent/actions/runs/51780671375) and [integration review](docs/INTEGRATION_REVIEW.md) for evidence boundaries.
- **Boundary:** a verified local file is not evidence that an external meeting, email, booking, or other outside task happened. No external action is executed.

## Prototype: intent to artifact
KARYA explores candidate strategies, estimates expected utility under uncertainty, offers explicit approval, creates a real local work artifact, verifies byte-for-byte output, and maintains a SHA-256 linked event ledger. If an action fails, it recommends an available alternative; no alternative runs without fresh approval. The current recommended route and its highlight agree, including after reload; attempted routes are not actionable. An alternative may deliver only partial progress; a verified artifact is not proof of goal completion. This is a research prototype for Sarvam's Stop Procrastinating track, not a production agent or an externally validated completion benchmark.

## Run on Android or desktop
Requires Python 3.10+ and no third-party packages.

```sh
# Termux (if needed): pkg install python
python server.py
# Open http://127.0.0.1:8765 in the same device's browser.
```

Demo mode works locally and is explicitly non-AI. It generates simple templates, not model responses. The English workshop example loads a fixed fictional 45-minute workshop case with an agenda, checklist and local draft; changing the prompt returns to generic templates. A separate Telugu fixture remains for language support tests. The header identifies the last successfully displayed result, independently of the next engine selection. To enable real Sarvam planning, securely set SARVAM_API_KEY in your own terminal environment before starting the server; never commit a secret or enter it into chat. For example, in a trusted shell use `read -s SARVAM_API_KEY; export SARVAM_API_KEY` then `python server.py`. Live planning defaults to a durable cap of 10 API attempts per UTC day, configurable with KARYA_MAX_CALLS_PER_DAY (1–50). A call cap is not a rupee or credit guarantee; monitor actual provider balance. Live calls use Sarvam's V2 chat completions endpoint, model sarvam-105b, with a simplified strict JSON schema, a fully populated unrelated format example, and independent strict local validation, explicit V2 reasoning disable (`reasoning_effort: "none"`), a 2,200-token cap, no automatic retries and classified error reports. The provider schema constrains shape, not usefulness; the app verifies the exact candidate shape, allowed tools, numerical bounds, finish reason and non-placeholder content before creating a run. Errors include bounded status, recognized completion/request identifiers, token counts, and allowlisted invalid field paths/reasons when applicable; raw prompts, responses and secrets are not logged. Live model responses that contain placeholder-only or duplicated candidate titles/content are rejected before planning; this is a narrow output-quality guard, not a guarantee of semantic correctness. Actual live calls must be verified using authorized credentials; mocked tests alone do not establish live capability. Optional “105B + Prism critique” mode sends one additional bundled request to Sarvam Prism (same daily attempt cap), collects per-candidate goal fit and missing-context opinions, and blends goal fit into benefit (65% original, 35% critique). It does not treat goal fit as execution-success probability. If Prism fails or the cap is reached, preserve planner options and label the missing critique. The human still reviews and approves every action.

## Run tests and benchmark

```sh
python -m unittest discover -s tests -v
python benchmark.py
```

The benchmark uses seeded artificial cases. It compares direct greedy selection against two-step chance-tree lookahead. It is **not** a claim of general model accuracy or market superiority. Probabilities in live plans are model estimates, not calibrated on this task. Do not overstate results.

## Design language

KARYA uses an original graphite-and-electric-jade brand, a sculptural vector mark, clear result provenance, a visual execution pipeline, responsive strategy cards and a verification ledger. The interface is English by default, with restrained motion and reduced-motion support. Live inputs can use other supported languages.

## Architecture
- **Model adapter:** candidate outputs bounded and validated; only markdown, checklist, and local draft email tools are allowed. No external messages or other external actions.
- **Strategic decision engine:** evaluate expected result benefit minus time cost (estimated human minutes to review and prepare the local artifact, not the duration of the underlying event) and risk, plus discounted fallback utility in a bounded stochastic tree. The engine additionally stress-tests probability estimates under deterministic ±0.15 perturbations (individual and simultaneous up/down scenarios, deduplicated at bounds) and reports worst tested utility, max regret, and number of top-ranked scenarios. These are hypothetical sensitivities, not measured confidence bounds. This is a chess-inspired expectimax-like planning approach, not a claim to solve arbitrary multi-player games.
- **Evidence-aware memory:** local success/failure counts and a smoothed file-write rate are tracked separately. They do not claim to measure whether a plan was useful, so they no longer alter the model's estimated usefulness probability. Real calibrated semantic feedback would require an explicit measurement of goal progress.
- **Execution and verification:** actual file creation, readback hash verification, single-run completion guard and explicit failure recovery.
- **Integrity:** SHA-256 hash chain detects modification relative to a trusted head; the ledger is not a signed or immutable chain. Artifact bytes are verified before downloading. Export the audit JSON and artifact and independently check them with `python verify_audit.py karya-audit.json --artifact karya-artifact.md --trusted-head <separately-retained-head>`. If no head is retained externally, the check is self-contained, not an external authenticity proof.
- **Privacy:** local loopback only; goal and artifacts remain in local data, except the explicit live Sarvam request. Do not share the server publicly; no multi-user authentication.

## Official references
- [Sarvam Year-End Hackathon FAQ](https://www.sarvam.ai/year-end-hackathon/faq)
- [Sarvam chat API](https://docs.sarvam.ai/api/token-factory/chat-completions)
- [Sarvam Prism decisions API](https://docs.sarvam.ai/api/token-factory/decisions-api)
- [Anthropic: agent evaluations](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

## Current synthetic result

In the seeded 120-case fixture (see docs/benchmark.json), greedy and lookahead both completed 85.83% of tasks. Lookahead achieved slightly higher simulated net utility (0.4014 vs 0.3925) and fewer average minutes (6.517 vs 6.575). This is a small synthetic difference, not a proof of broad improvement.

## Roadmap
Live synthetic integration checks passed for 105B, Prism, Saaras and Bulbul. A subsequent December 26 live browser scenario returned placeholder-only candidates despite valid JSON; a later live validation failed safely. This guard rejects that response class in local tests. A single approved V2 JSON-object test stopped normally with 356 output tokens and zero reasoning tokens, but failed the local candidate schema check. It confirmed the explicit reasoning-off parameter, not planner quality. The general strict schema and reviewed workshop adapter are verified separately: three controlled synthetic voice flows and one actual dynamic reviewed-workshop HTTP route passed. See the linked integration review and live proof below. Structural and byte-integrity checks do not establish semantic quality. Three owner-operated natural-speaker REST checks reported a successful English example and partial Hindi/Telugu examples. Improve transcription review, measure semantic preservation on representative consented cases, calibrate uncertain action choices, and extend tools only when evidence justifies them.

## Phone-friendly verification with GitHub Actions

The public repository's standard GitHub-hosted runner is free ([GitHub billing docs](https://docs.github.com/en/actions/concepts/billing-and-usage)). The normal **KARYA no-credit verification** workflow runs local unit, HTTP, synthetic benchmark and real Chromium mobile/desktop browser tests without any Sarvam key or credits.

The second workflow **KARYA live Sarvam smoke (manual only)** is a one-time smoke test with at most two model requests (105B then Prism), no retries, fixed synthetic inputs, and no raw response, private data or API key in logs. To run:
1. In the repository, go to Settings → Secrets and variables → Actions → New repository secret. Name it `SARVAM_API_KEY` and enter the key yourself in that private field; do not paste keys into chat or commit them.
2. In Actions, choose **KARYA live Sarvam smoke (manual only)** and run on `main` only after confirming available Sarvam credits. It never runs on push.
3. Review the workflow result. Rotate/remove the secret when no longer needed. A passing live smoke establishes API wiring on a synthetic scenario, not real-world task quality.


Typography: Manrope regular and bold are bundled locally under the SIL Open Font License (see static/fonts/OFL.txt). No paid font or third-party font request is required. The KARYA mark and wordmark treatment are project artwork.

## Optional voice workspace
The English-first interface optionally supports voice input and spoken result summaries in Telugu, Hindi/code-mix (including the target Hyderabadi Hindi use case), and Indian English. Record up to 20 seconds in a supported browser on localhost; explicitly select Transcribe to send audio to Sarvam Saaras v4 in code-mix mode. Optionally provide a short list of relevant technical terms (e.g. product names). Saaras receives the terms and word-timing request in the same call. Review and edit the transcript, check numerical constraints and missing information, and confirm the reviewed intent before planning. Edits reset confirmation; the on-screen review does not claim word-level confidence. A voice-origin plan records the client-declared review in its audit events. Approval of a proposed artifact remains separate. Bulbul v3 (speaker shubh) can read a bounded result summary after a user opts in, or on explicit request. Replays in the same displayed result/language reuse the audio. This is turn-based voice assistance, not a streaming full-duplex agent; voice input cannot execute anything automatically. Natural-speaker accuracy remains uncalibrated. The initial three owner-operated REST examples were not browser-microphone or end-to-end KARYA tests, and no personal samples or transcripts are stored in this repository.
Both speech calls count against the existing daily global attempt cap and an additional `KARYA_MAX_VOICE_CALLS_PER_DAY` cap (default 6, range 1–12). No automatic live smoke, no keys in browser; recording is not uploaded until explicit transcription, and no audio is persisted on the server. Text mode remains usable without a key or microphone permission. See [Saaras STT](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) and [Bulbul TTS](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/rest-api).

A separate manual-only **KARYA live voice smoke** workflow checks three short synthetic TTS→STT round trips, at most six API attempts total, no retries, no raw audio or transcript logs. Do not run it until the owner confirms available credits. Synthetic Hindi/code-mixed speech is not evidence of natural Hyderabadi dialect recognition. Owner-operated example tests are not population-level evidence; the new review and keyterm wiring are verified with local fixtures until separately authorized live validation.


### Critical detail review for voice

Before exploring strategies, explicitly review people/quantities, time/dates, budget/limits, context/uncertainty, and requested outputs. Edit incorrect text or state unknown facts explicitly; choose “Not relevant” only when it truly does not apply. All five categories plus final confirmation are required for voice-origin plans. Editing clears review; stale plans cannot execute against changed intent. No extra provider call is required. This is a human review safeguard, not an automatic recognition-accuracy detector. See [integration review](docs/INTEGRATION_REVIEW.md).

For a separately authorized one-call 105B quality validation, run `KARYA_ALLOW_SINGLE_LIVE_VALIDATION=yes python -m scripts.plan_live_validation` with a configured server-side key. This is manual only, never part of no-credit CI, and requires new owner approval for the live call. It checks a synthetic agenda's concrete time blocks, participants, budget and unconfirmed venue before verifying the approved file and audit. This oracle selects the agenda explicitly; it does not verify that the agenda was the highest-ranked recommendation.

### Reviewed workshop planner (optional)

For a free workshop whose venue is not confirmed, select **Use reviewed workshop planner** after entering or reviewing your goal. Explicitly choose the weekday, attendee count, duration and draft language, then confirm the facts. The typed planner produces a timed agenda and separate preparation checklist; a deterministic header preserves the reviewed facts and the actual integer minute blocks must sum to the selected duration. Local Demo uses a fixed template populated from your reviewed details; Sarvam live mode uses one actual structured request on your own configured server-side key. A separate Prism critique is optional. Review the proposed file before approving; editing the goal or workshop fields requires a new plan. For other tasks, including paid or confirmed-venue workshops, leave this option off and use General planning. The checks are bounded safeguards, not semantic certainty.

## Public judge demo (deployment preparation)

Run the separate `public_demo.py` service on Render Free with the public repository, Python runtime, build command `python -m compileall -q .`, and start command `python public_demo.py`. Health path `/health`. The service requires Render's exact external hostname, binds the provided `PORT`, and refuses startup if a Sarvam API key is present. Never supply a key or payment method for this demo. Local mode is still `python server.py` and retains the genuine Sarvam integrations when configured privately.

The public service is deterministic and labeled **PUBLIC INTERACTIVE DEMO — NO API CREDITS**. It uses the actual ranking, approval, local artifact creation, SHA-256 readback and audit code. It intentionally disables provider requests and microphone. Two visitors receive separate random HttpOnly, Secure, SameSite cookies and distinct ephemeral stores. A strict same-origin POST gate, bounded session/time/request limits, and download authorization prevent cross-session reads. Use synthetic goals only. Download results before leaving; free hosting may sleep or restart, and sessions expire within one hour. This is a hackathon demo, not a hardened production multi-tenant service or an always-on promise.

Actual separate Sarvam proof: [Hindi](https://github.com/aadivsaaho/karya-agent/actions/runs/51933544044), [Telugu](https://github.com/aadivsaaho/karya-agent/actions/runs/51935651530), [English](https://github.com/aadivsaaho/karya-agent/actions/runs/51935885477) controlled synthetic voice flows and [dynamic reviewed UI/server route](https://github.com/aadivsaaho/karya-agent/actions/runs/51940191603) (actual 105B, 24 participants, 60 minutes). Natural-accent and general-purpose accuracy remain pending.


## Momentum: the step after artifact verification (draft)

After a route is approved and its file is verified, KARYA offers a two-minute next step, tied to that specific route. Blocker choices offer reversible next steps without another model call or external execution. An optional start button records only your own indication that you have started.

If the user explicitly enables measurement, the browser tab stores timing markers for elapsed time from opt-in to the self-reported start, a fixed blocker category, and the self-reported status of the original goal. The optional JSON report contains elapsed seconds, not raw timestamps or the run identifier. No goal text, uploaded audio, real name or server-side telemetry is included; the user can clear the measurement, and a new plan replaces it. All user-reported metrics are separate from the immutable-relative-to-head file audit; there is no claimed causal reduction in procrastination. [Human pilot protocol](docs/HUMAN_PILOT.md) describes the baseline and validation method. This draft does not change Sarvam providers, cost caps, or public demo permissions.
