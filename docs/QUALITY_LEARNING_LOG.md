# KARYA quality learning log

This records observations, hypotheses, fixes, and verified results. A passing file-integrity check is not proof that a real-world task was completed. Synthetic test results are not human-user results. Never record personal test recordings or tokens here.

## Historical failure patterns (Dec 25–27)

- Structured JSON can have the right shape but empty/placeholder content; validate locally before approving.
- Transcription can drop critical words, confuse workshop details, dates and numbers, especially with code-mixed speech. Preserve the editable transcript and reviewed facts. Synthetic speech checks passed separately, not a claim of natural-accent accuracy.
- Workshop agenda durations, participant count, venue unknown and free budget were sometimes wrong despite shape validation. Use independent fact and time-sum checks; do not silently change numbers.
- Long native-language content may hit the output bound. Keep concise, preserve required sections, reject oversized/partial responses.
- A real first-time user did not understand the old UI or find the next action. Technical evidence distracted from the main workflow. Guided UI and fewer controls were deployed; independent post-redesign user completion is still unverified.
- Homepage language/script selection previously did not persist through later UI steps. A new candidate maintains guided UI language and preserves user/generated text; 8 browser locale cases and no-credit CI passed.

## Dec 27, 20:43 IST — specialist live round 1

- Experiment: exact candidate b949373; [manual workflow](https://github.com/aadivsaaho/karya-agent/actions/runs/52128342954). Three 105B calls (English procurement, Telugu college project, Hindi travel preparation); no automatic retries or purchases. Both choices must independently fulfill every request; generated artifacts were checked against synthetic constraints and approval/readback.
- Result: 0/3 complete test cases. Each request produced two substantially useful drafts; file readback and audit passed. English option 1 omitted its requested supplier-call checklist; option 2 omitted a usable comparison table (manual review). English also showed an unintended Hindi label. Telugu option 2 omitted the BSc first-year audience; roles were present despite the initial literal rubric missing paraphrases. Hindi option 2 omitted the explicit unknown fare from the standalone content.
- Root cause hypothesis: competing single-format instructions and language-label examples encouraged splitting deliverables and mixing scripts; critical context was not consistently repeated in each standalone option. No claim that the model itself was updated.
- Fix: require composite requests to produce two independent Markdown artifacts, each with every requested section and a compact facts header. Specify only the target-language first-action label. Tighten candidate verification for composite format and unintended English script mixing; recognize equivalent Telugu role wording. Repeat the same synthetic inputs so the comparison is meaningful.
- Local verification after prompt change: 98 Python tests + nine action-state JS tests + inline guidance JS passed. New live retest is pending. Public site unchanged until all gates pass.

## Next gate

Inspect both alternatives from each real model call for substantive completeness, factual faithfulness, unsupported assertions and practical actionability. Verify no-credit CI on the exact candidate. Deploy only a passing coherent revision; verify public workflow afterward. Keep real-user and natural-voice testing distinct from synthetic tests.
