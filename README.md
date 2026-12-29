# KARYA — Voice to Work

<img src="static/mark.svg" width="64" alt="KARYA strategic route mark">

**Think ahead. Act with proof.**

KARYA helps people stop postponing digital work by turning a spoken or typed intention into a reviewed, usable document and one achievable next action. It is built for Sarvam's **Stop Procrastinating** track. It does not just remind you to work; it helps prepare the work.

**[Try KARYA live](https://aadivsaaho.pythonanywhere.com/) · [Open the fixed workshop (choose Local demo first)](https://aadivsaaho.pythonanywhere.com/?advanced=1) · [Watch the 97-second demonstration (earlier release)](https://aadivsaaho.pythonanywhere.com/demo) · [Download MP4](https://raw.githubusercontent.com/aadivsaaho/karya-agent/main/evidence/KARYA_Voice_to_Work_Final_Demo.mp4) · [Recording provenance](evidence/KARYA_Voice_to_Work_Final_Demo_Provenance.md) · [Evidence and verification](#evidence-and-verification)**

The 97-second video was recorded on an earlier one-button release, before PR59/PR60 voice reliability corrections. It is not a recording of the current release. It includes actual browser footage of the simplified one-button UI, a clearly labeled controlled mobile voice replay and a separate actual Bulbul v3 product welcome generated through the consent-controlled route. The player is a standalone page; no account, API key or model calls are required to watch. [Recording timeline and hashes](evidence/KARYA_Voice_to_Work_Final_Demo_Provenance.md).

## Judge walkthrough — under two minutes

1. Open KARYA. Choose **Speak your task** or **Type your task**. State the deadline, audience, requirements and requested output; review the details and mark missing facts as unknown.
2. Continue to two useful alternative drafts; compare the recommendations and select the one that fits your task. Review the entire proposed result before approving.
3. After approval, the saved local artifact and verification receipt appear. Export the formatted document, direct PDF, Print PDF, or copy the text. Take the suggested first step.

**Voice to Work:** tap the single round **KARYA Assistant** button in the bottom navigation rail. After microphone permission, KARYA speaks a brief welcome, asks for the conversation language, then listens when its speech ends. A selected language is retained for the session, including code-mixed speech; switching requires separate confirmation. Ask for examples, required details, or output formats; say your task, confirm the recognized words, choose and approve a draft, and request an export using stage-specific spoken confirmations. Tap the same button to stop. English, Telugu and Hindi are supported. No extra FAQ or guide panel crowds the homepage; the original manual workflow remains available. This is turn-based listening and replying, not open-mic or full-duplex. Some browser permissions and downloads still require a tap; no automatic approval.

**No-credit fallback (no live provider calls):** [open Advanced settings](https://aadivsaaho.pythonanywhere.com/?advanced=1), explicitly choose **Local demo (not AI)** under Advanced settings, then select **Workshop example**. Opening the link alone does not select Local demo while live mode is available. Confirm the details, choose the 45-minute agenda, approve and download. This is a fixed fictional example, clearly not a live model response. No account or key needed.

**Public trial:** the shared 300-credit reservation ceiling is not an individual allowance or a provider-enforced spending cap. Live calls end at 30 December 2026, 00:00 IST or sooner if the budget is exhausted. The no-key sample remains available. Use fictional, non-sensitive tasks.

## Four Sarvam products, one outcome

| Product | Actual role |
|---|---|
| **Saaras v4** | Transcribes voice to text for the user to review and correct. |
| **Sarvam 105B** | Builds distinct, usable draft options from reviewed task facts; answers scoped KARYA onboarding questions on request. |
| **Prism** | Offers independent advisory goal-fit and missing-context judgments for draft comparison; a human selects and approves. |
| **Bulbul v3** | Speaks onboarding answers, signed task read-back, options, review context and result guidance in supported languages. |

KARYA's workflow is Understand → Anticipate → Execute → Verify. The execution is limited to reviewed local digital artifacts. A verified receipt establishes byte integrity, not that a school submission, email, booking or other real-world task happened. KARYA never sends, books or buys on a user's behalf.

## Evidence and verification

**Verified production baseline:** [PR60 deployed merge `07544407c`](https://github.com/aadivsaaho/karya-agent/commit/07544407c6a2ccdcab3e3846368d1d32d420cf83), [exact tested candidate `e81613b63`](https://github.com/aadivsaaho/karya-agent/commit/e81613b63cef772ce104e75bd410b096da2ed450) and [CI 52460575577](https://github.com/aadivsaaho/karya-agent/actions/runs/52460575577): 163 Python/HTTP tests and all 18 verification stages passed, including controlled Chromium voice, manual approval/export and PDF regressions. Production health, byte-identical served JS, a free workshop artifact, audit and unchanged shared quota were checked after deployment. This is controlled verification, not proof of natural Android microphone acceptance.

**Inspect a permanent approved sample:** [331-byte workshop document](https://github.com/aadivsaaho/karya-agent/blob/07544407c/evidence/KARYA_Local_Demo_Agenda.md) · [verification record](https://github.com/aadivsaaho/karya-agent/blob/07544407c/evidence/KARYA_Local_Demo_Audit.json). SHA-256 `066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1` matches the saved sample. This proves artifact integrity, not that the workshop occurred. Judges can use the fixed local demo and recorded video after live AI access ends.

Earlier release evidence:

| Evidence | What it establishes |
|---|---|
| [Single-button mobile flow and regression](https://github.com/aadivsaaho/karya-agent/actions/runs/52372169629) | Actual Chromium UI tests confirmed a single accessible button, no overlap with the original CTA, two natural fixed-help questions followed by ten spoken work turns through a local verified receipt and PDF, permission denial without provider calls, stop/late cancellation, and English/Telugu/Hindi question routing. Speech responses are controlled fixtures, not a real microphone interview. |
| [Combined single-button release CI](https://github.com/aadivsaaho/karya-agent/actions/runs/52374122399) | All 156 Python/HTTP tests and browser checks passed for the integrated UI and standalone player, including the original manual path. The revised media files carry their own exact SHA-256 in the recording provenance. |
| [Standalone player verification](https://github.com/aadivsaaho/karya-agent/actions/runs/52371898673) | A supported Chrome Stable browser on mobile viewport played the public demo fixture and sought using actual range responses, without cookies, login, or provider calls. The final revised media is separately byte-verified. |
| [Actual revised Bulbul welcome](https://github.com/aadivsaaho/karya-agent/actions/runs/52374201040) | Exact one-button source consent-controlled WSGI path, one actual Bulbul v3 attempt and one isolated reservation; 13.536-second decoded MP3, SHA-256 `584d4d2ad8f85b7ff7167f4bbfea3d0c2cf44cb9a05c0b35f3a8918bab8b9824`. No natural user microphone. |
| [Exact original Voice to Work CI](https://github.com/aadivsaaho/karya-agent/actions/runs/52338591323) | 150 Python tests and all browser/regression stages passed; controlled Chromium replay tested voice commands, explicit confirmation, approval/download, cancellation, and the existing text workflow. |
| [Controlled six-request real-provider integration](https://github.com/aadivsaaho/karya-agent/actions/runs/52341025664) | Actual Bulbul → Saaras → signed read-back → 105B + Prism → selected review audio; synthetic user approval saved an independently verified original. No retries or new purchases. |
| [Post-cutoff mobile verification](https://github.com/aadivsaaho/karya-agent/actions/runs/52344996770) | Exact language-repair candidate, simulated after-trial clock, live AI and voice disabled; free sample reviewed, approved and exported a real A4 PDF in mobile Chromium. Zero requests and reservations. This tests fallback logic, not future uptime. |
| [Exact corrected release](https://github.com/aadivsaaho/karya-agent/commit/f29e30fb2674551e0a2d78da8f3bd884e9f67632) | [Full CI](https://github.com/aadivsaaho/karya-agent/actions/runs/52344792320) and [one real 105B English retry after the fix](https://github.com/aadivsaaho/karya-agent/actions/runs/52347296838) passed: both drafts had English first actions and preserved the specified facts. |
| Historical public live check (Dec 28) | Earlier deployed language-repair runtime produced an actual Bulbul welcome MP3 (7.992 seconds), before the one-button UI revision. A hosted 105B/Prism presentation test preserved all facts and English first action; the two titled options were too similar, a known issue under review. A user-approved fictional draft was saved and [its actual two-page A4 PDF](evidence/KARYA_Hosted_English_Presentation_f29e30f.pdf) downloaded and visually inspected. |
| [Prior actual Telugu A4 PDF](evidence/KARYA_Live_Telugu_Workshop_27a7eba.pdf) | Earlier hosted English-to-Telugu result translation, approved download and preserved original. |
| Founder natural speech pilot (Dec 28) | Three spoken-language tests: Telugu reviewed result and translated download; Hindi and English transcript retests preserved important details after correction. No claim of population-level speech accuracy. |
| Day 3 usability feedback | A novice needed help understanding the original interface; subsequent UI simplification, direct examples and optional voice onboarding address this first-use confusion. |

The controlled CI microphone and replies are simulated; that replay is not a recording of a natural end-to-end Android voice conversation. The separate real-provider tests use synthetic speech and the new actual fixed welcome is authentic Bulbul audio obtained through the isolated consent-controlled WSGI route. These evidence layers are distinct. Fully hands-free natural speech across every stage, including browser permission handling, is not yet independently verified.


## Run locally

Python 3.10+; no third-party packages for the local server.

```sh
KARYA_DATA="$(mktemp -d)" python server.py
# Open http://127.0.0.1:8765/?advanced=1
```

Use **Local demo (not AI)** for the no-key path; select the workshop example and follow the review and approval flow. To enable Sarvam live mode on your own trusted computer, configure the `SARVAM_API_KEY` environment variable securely, outside version control. Never put a key in the browser, public repository or chat. The live adapter uses a bounded request/day cap and no automatic retries. See [public hosting and live model details](docs/INTEGRATION_REVIEW.md).

```sh
python -m unittest discover -s tests -v
python benchmark.py
python verify_audit.py evidence/KARYA_Local_Demo_Audit.json --artifact evidence/KARYA_Local_Demo_Agenda.md
```

GitHub Actions runs the normal free **KARYA no-credit verification** workflow without provider secrets. The manual-only live workflows consume existing Sarvam credits; run them only with owner authorization and an available server-side key. Do not enable automatic retries or top-ups.

## Design, safety and limitations

- **Task scope:** KARYA produces plans, agendas, checklists, draft messages, research preparation and other supported local documents. It asks for important missing context before creating results. It does not perform external work or guarantee factual accuracy.
- **Review:** the user's language and task facts are preserved; voice transcripts are editable and must be confirmed. Unknown information is not invented. Result translations are reviewed separately and do not overwrite the saved original.
- **Voice:** the single AI voice button is opt-in. Explicit spoken confirmation pairs govern actions. Voice-led work is limited to ten foreground work turns plus at most two fixed-help turns, with a three-minute hard wall; the KARYA-only dynamic guide has a three-question limit. No listening while KARYA speaks, no background mic, cancellation on stop or stale state. Long or uncertain inputs move to visible controls. Voice can request an existing export, not guarantee that a browser or OS completes a download automatically.
- **Artifact integrity:** actual local file creation and SHA-256 readback, linked planned/approved/verified audit events, visitor isolation, a bounded shared trial and no client-side keys. A separately trusted ledger head is needed for external authenticity; a hash alone does not prove real-world work or correctness.
- **Foresight:** bounded strategy scores and uncertainty sensitivity support comparison and recovery. Model ratings are advisory; synthetic benchmark values are not measured productivity gains. Optional tab-local Momentum records only user-reported progress.
- **Presentation:** native Telugu/Hindi and Roman-script controls; English-first interface. Direct A4 PDF is visual (not selectable-text), editable HTML and copy preserve text. The brand uses black, warm ivory and khaki, an original mark, and bundled Manrope (SIL Open Font License).
- **Privacy:** no personal voice recordings or transcripts are published in the repository. Use non-sensitive test tasks. The browser microphone requires permission; explicit recording/transcription or opt-in voice work sends audio to the provider.
- **Research boundary:** optional explicit lookup is limited to Wikipedia/Crossref metadata, not general web browsing, real-time prices, bookings or factual authority. 
- **Known limitation:** full natural Android voice-to-work, multilingual accent accuracy and causal procrastination reduction need broader consented evaluation. There is no claim of measured market superiority.

## Additional verification and earlier milestones

- [Fixed workshop original Markdown](evidence/KARYA_Local_Demo_Agenda.md), [matching audit](evidence/KARYA_Local_Demo_Audit.json), and SHA-256 `066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1` demonstrate the deterministic workflow; this is not a model output.
- [Earlier 77-second actual browser demo](evidence/KARYA_Final_Demo_Dec28.mp4) and [provenance](evidence/KARYA_Final_Demo_Dec28.md): earlier release, including actual hosted translation and exact PDF proof; not a recording of the current voice mode.
- Earlier synthetic voice integrations: [Telugu](https://github.com/aadivsaaho/karya-agent/actions/runs/51935651530), [Hindi](https://github.com/aadivsaaho/karya-agent/actions/runs/51933544044), [English](https://github.com/aadivsaaho/karya-agent/actions/runs/51935885477).
- [Actual Telugu onboarding Q&A and Bulbul narration](https://github.com/aadivsaaho/karya-agent/actions/runs/52331272897) in a separate exact candidate; one text answer and verified MP3, synthetic question.
- [Quality learning log](docs/QUALITY_LEARNING_LOG.md), [integration review](docs/INTEGRATION_REVIEW.md), [human pilot protocol](docs/HUMAN_PILOT.md), [synthetic benchmark](docs/benchmark.json).

## Official references

[Sarvam AI Year-End Hackathon FAQ](https://www.sarvam.ai/year-end-hackathon/faq) · [Sarvam chat API](https://docs.sarvam.ai/api/token-factory/chat-completions) · [Prism decisions API](https://docs.sarvam.ai/api/token-factory/decisions-api) · [Saaras](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) · [Bulbul](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/rest-api).
