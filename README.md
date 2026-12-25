# KARYA — Verifiable Strategic Execution

<img src="static/mark.svg" width="64" alt="KARYA strategic route mark">

An intelligent, approval-driven AI agent that turns human intentions into completed actions. Powered by Sarvam AI.

## Prototype: intent to artifact
KARYA explores candidate strategies, estimates expected utility under uncertainty, offers explicit approval, creates a real local work artifact, verifies byte-for-byte output, and maintains a SHA-256 linked event ledger. If an action fails, it recommends an alternative; no alternative runs without fresh approval. This is a research prototype for Sarvam's Stop Procrastinating track, not a production agent or an externally validated completion benchmark.

## Run on Android or desktop
Requires Python 3.10+ and no third-party packages.

```sh
# Termux (if needed): pkg install python
python server.py
# Open http://127.0.0.1:8765 in the same device's browser.
```

Demo mode works locally and is explicitly non-AI. It generates simple templates, not model responses. The English workshop example loads a fixed fictional 45-minute workshop case with an agenda, checklist and local draft; changing the prompt returns to generic templates. A separate Telugu fixture remains for language support tests. The header identifies the last successfully displayed result, independently of the next engine selection. To enable real Sarvam planning, securely set SARVAM_API_KEY in your own terminal environment before starting the server; never commit a secret or enter it into chat. For example, in a trusted shell use `read -s SARVAM_API_KEY; export SARVAM_API_KEY` then `python server.py`. Live planning defaults to a durable cap of 10 API attempts per UTC day, configurable with KARYA_MAX_CALLS_PER_DAY (1–50). A call cap is not a rupee or credit guarantee; monitor actual provider balance. Each live call has a 2,200 output token cap and no automatic retries. Live calls use Sarvam's V2 chat completions endpoint, model sarvam-105b, with strict structured JSON output and independent local validation, no automatic retries and explicit error reports. Actual live calls must be verified using authorized credentials; mocked tests alone do not establish live capability. Optional “105B + Prism critique” mode sends one additional bundled request to Sarvam Prism (same daily attempt cap), collects per-candidate goal fit and missing-context opinions, and blends goal fit into benefit (65% original, 35% critique). It does not treat goal fit as execution-success probability. If Prism fails or the cap is reached, preserve planner options and label the missing critique. The human still reviews and approves every action.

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
- **Strategic decision engine:** evaluate expected result benefit minus time cost and risk, plus discounted fallback utility in a bounded stochastic tree. The engine additionally stress-tests probability estimates under deterministic ±0.15 perturbations (individual and all-down scenarios) and reports worst tested utility, max regret, and number of top-ranked scenarios. These are hypothetical sensitivities, not measured confidence bounds. This is a chess-inspired expectimax-like planning approach, not a claim to solve arbitrary multi-player games.
- **Adaptive memory:** local success/failure counts blend a Beta-posterior mean into the prior estimate with bounded weight. This is statistical adaptation, not biological learning.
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
Verify live Sarvam API using an authorized key; calibrate uncertain action choices on real evaluations; verify optional Prism critique; add Saaras voice only if meaningful. Extend adapters after core evaluation and real user testing.

## Phone-friendly verification with GitHub Actions

The public repository's standard GitHub-hosted runner is free ([GitHub billing docs](https://docs.github.com/en/actions/concepts/billing-and-usage)). The normal **KARYA no-credit verification** workflow runs local unit, HTTP, synthetic benchmark and real Chromium mobile/desktop browser tests without any Sarvam key or credits.

The second workflow **KARYA live Sarvam smoke (manual only)** is a one-time smoke test with at most two model requests (105B then Prism), no retries, fixed synthetic inputs, and no raw response, private data or API key in logs. To run:
1. In the repository, go to Settings → Secrets and variables → Actions → New repository secret. Name it `SARVAM_API_KEY` and enter the key yourself in that private field; do not paste keys into chat or commit them.
2. In Actions, choose **KARYA live Sarvam smoke (manual only)** and run on `main` only after confirming available Sarvam credits. It never runs on push.
3. Review the workflow result. Rotate/remove the secret when no longer needed. A passing live smoke establishes API wiring on a synthetic scenario, not real-world task quality.


Typography: Manrope regular and bold are bundled locally under the SIL Open Font License (see static/fonts/OFL.txt). No paid font or third-party font request is required. The KARYA mark and wordmark treatment are project artwork.
