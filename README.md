# KARYA — Voice to Work

<img src="static/mark.svg" width="64" alt="KARYA strategic route mark">

**Think ahead. Act with proof.**

KARYA helps people stop postponing digital work by turning a spoken or typed intention into a reviewed, usable document and one achievable next action. It is built for Sarvam's **Stop Procrastinating** track. It does not just remind you to work; it helps prepare the work.

**[Try KARYA live](https://aadivsaaho.pythonanywhere.com/) · [Open the fixed workshop (choose Local demo first)](https://aadivsaaho.pythonanywhere.com/?advanced=1) · [Watch the current-release 60-second proof walkthrough](evidence/KARYA_PR63_Live_Workflow_Proof.mp4) · [Watch the 97-second demonstration (earlier release)](https://aadivsaaho.pythonanywhere.com/demo) · [Download MP4](https://raw.githubusercontent.com/aadivsaaho/karya-agent/main/evidence/KARYA_Voice_to_Work_Final_Demo.mp4) · [Recording provenance](evidence/KARYA_Voice_to_Work_Final_Demo_Provenance.md) · [Evidence and verification](#evidence-and-verification)**

The 97-second video was recorded on an earlier one-button release, before PR59/PR60 voice reliability corrections. It is not a recording of the current release. It includes actual browser footage of the simplified one-button UI, a clearly labeled controlled mobile voice replay and a separate actual Bulbul v3 product welcome generated through the consent-controlled route. The player is a standalone page; no account, API key or model calls are required to watch. [Recording timeline and hashes](evidence/KARYA_Voice_to_Work_Final_Demo_Provenance.md).

## Judge walkthrough — under two minutes

1. Open KARYA. Choose **Speak your task** or **Type your task**. State the deadline, audience, requirements and requested output; review the details and mark missing facts as unknown.
2. Continue to two useful alternative drafts; compare the recommendations and select the one that fits your task. Review the entire proposed result before approving.
3. After approval, the saved local artifact and verification receipt appear. Export the formatted document, direct PDF, Print PDF, or copy the text. Take the suggested first step.

**Page audio guide.** Tap the speaker at the bottom for instructions in the language selected at the top. Tap again to stop. If a matching local voice is unavailable, read the same instructions in the navigation area. The speaker never requests a microphone, calls a model or performs a task. To dictate, choose **Speak your task** in task entry and check the transcript before continuing.

**No-credit fallback (no live provider calls):** [open Advanced settings](https://aadivsaaho.pythonanywhere.com/?advanced=1), explicitly choose **Local demo (not AI)** under Advanced settings, then select **Workshop example**. Opening the link alone does not select Local demo while live mode is available. Confirm the details, choose the 45-minute agenda, approve and download. This is a fixed fictional example, clearly not a live model response. No account or key needed.

**Public trial:** the shared 300-credit reservation ceiling is not an individual allowance or a provider-enforced spending cap. Live calls end at 30 December 2026, 00:00 IST or sooner if the budget is exhausted. The no-key sample remains available. Use fictional, non-sensitive tasks.

## Four Sarvam products, one outcome

| Product | Actual role |
|---|---|
| **Saaras v4** | Transcribes voice to text for the user to review and correct. |
| **Sarvam 105B** | Builds distinct, usable draft options from reviewed task facts. |
| **Prism** | Offers independent advisory goal-fit and missing-context judgments for draft comparison; a human selects and approves. |
| **Bulbul v3** | Provides optional live result summaries and advanced voice replies. Page guides use local device speech. |

KARYA's workflow is Understand → Anticipate → Execute → Verify. The execution is limited to reviewed local digital artifacts. A verified receipt establishes byte integrity, not that a school submission, email, booking or other real-world task happened. KARYA never sends, books or buys on a user's behalf.

## Evidence and verification

**Current deployed runtime — PR63:** [exact merged source `a0ee3cf`](https://github.com/aadivsaaho/karya-agent/commit/a0ee3cf0d2887c842066d2cbca20652420910692), [candidate CI (169 Python/HTTP tests, all 18 stages)](https://github.com/aadivsaaho/karya-agent/actions/runs/52527047276) and [successful post-merge CI on the exact published commit](https://github.com/aadivsaaho/karya-agent/actions/runs/52533621507). The hosted JS/CSS matched the tested candidate. The floating conversational companion was replaced with a per-page speaker, which uses matching local browser speech or localized written guidance and no Sarvam credits. The separate task microphone remains. The founder reported English, Telugu and Hindi page-guide playback in an isolated Android preview; this is not evidence of natural Android microphone recognition.

**[Current-release 60-second proof walkthrough](evidence/KARYA_PR63_Live_Workflow_Proof.mp4)** — actual sequential browser screenshots captured on the public deployed PR63 runtime on December 29, 2026, at approximately 21:38–21:39 IST, with explanatory captions. This is an edited evidence walkthrough, not continuous screen recording or new live AI generation. The fixed fictional workshop was explicitly reviewed, the 45-minute agenda selected, approved, and downloaded as the original 331-byte artifact and an actual A4 PDF. The saved artifact SHA-256 matched `066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1`; the 136,265-byte PDF opened and visibly preserved its 45-minute agenda, 15 beginners, free access, and unconfirmed venue. The audit showed planned, approved and verified. Shared credit estimates before and after were unchanged. The result-page speaker showed the documented written fallback because the capture browser lacked a matching local voice. No provider calls were made in this walkthrough. The video SHA-256 is `e719eb0888709059efdb5779aef91d8b68c325a0cddd9d81df769519cd1d3aaf`. The previous 97-second video remains the broader historical controlled voice/provider evidence, not footage of PR63.

**Earlier verified production baseline:** [PR60 deployed merge `07544407c`](https://github.com/aadivsaaho/karya-agent/commit/07544407c6a2ccdcab3e3846368d1d32d420cf83), [exact tested candidate `e81613b63`](https://github.com/aadivsaaho/karya-agent/commit/e81613b63cef772ce104e75bd410b096da2ed450) and [CI 52460575577](https://github.com/aadivsaaho/karya-agent/actions/runs/52460575577): 163 Python/HTTP tests and all 18 verification stages passed, including controlled Chromium voice, manual approval/export and PDF regressions. Production health, byte-identical served JS, a free workshop artifact, audit and unchanged shared quota were checked after deployment. This is controlled verification, not proof of natural Android microphone acceptance.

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

The earlier microphone and Bulbul evidence above describes the previous companion. Its controlled regression fixture is separate from the current page guide. Browser speech fixtures cannot establish which local voices a particular Android device offers.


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
- **Voice.** Task dictation and advanced voice tools are separate opt-in controls that can use live credits. The page speaker uses fixed instructions and requires a matching local browser voice. Changing task or result language does not select the guide language.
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
