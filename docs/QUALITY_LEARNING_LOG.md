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

## Dec 27, 20:46 IST — specialist live round 2

- [Manual retest](https://github.com/aadivsaaho/karya-agent/actions/runs/52128747861), exact ffccd332: three calls, cumulative six calls. Earlier missing checklist / audience / fare improved across outputs. Automated rubric 1/3 passed, but manual review spotted that English option 2 still had a bullet list instead of the requested table, so substantive completeness remains 0/3 for the strict release gate. Telugu option 2 incorrectly selected draft_email despite Markdown contents; Hindi option 2 selected checklist despite composite request. English delivery timing also conflated the decision deadline; do not invent requirements.
- Fix direction: narrow deterministic format contract for explicit tables and composite formats in EN/TE/HI; constrain actual JSON enum for both options to markdown when applicable and reject missing real tables locally. Preserve single-format tasks and never pretend format validation establishes full semantic accuracy. Do not deploy until exact provider output and CI are reviewed.
- Implemented and locally checked the deterministic gate: 99 Python tests pass, including regression for real Markdown table structure, all three language markers, missing-table rejection, and preserving the ordinary checklist/email schema. This still needs live provider verification.

## User-value and judging focus (Dec 27)

The official [hackathon FAQ](https://www.sarvam.ai/year-end-hackathon/faq) gives judges' review 90% of final score and the leaderboard 10%; the official live project-score rubric gives 0–10 each for end-to-end working functionality, Sarvam depth, usefulness, originality, and polish (50 leaderboard project-score points total). The detailed weighting within the separate 90% final judges review is not stated. Do not claim to know individual judges' preferences. Focus on measured usefulness in the chosen Stop Procrastinating track rather than padding feature count. Primary pilot audience: students with a looming assignment or group milestone and independent professionals postponing a concrete communication or planning task. Secondary examples include household procurement/trip preparation. This is a product hypothesis, not a claim about which population has the highest procrastination prevalence. Test a tangible outcome: time to first action, standalone output usefulness, preserved user constraints, and independent completion. Sarvam 105B, Prism, Saaras and Bulbul should be visibly purposeful, not added solely for points.

## Dec 27, 20:50 IST — specialist live round 3

- [Manual retest](https://github.com/aadivsaaho/karya-agent/actions/runs/52129204701), exact 5a258a8: 3 more calls, total 9. Telugu and Hindi passed explicit composite-format and fact checks with both standalone markdown artifacts, localized first actions, and verified saved bytes/audit. Outputs reviewed: useful draft/checklist, no invented temple or fare, no omitted BSc context. English failed the pre-existing invalid_drafts guard (placeholder or duplicate candidate content/title; provider response finished normally). No action was executed. Because the error category combines several possibilities, do not assert exact provider root cause.
- Improvement: strict automated complete cases 0/3 -> 1/3 (manual quality rejected English table) -> 2/3. Not a general accuracy percentage. English-specific table prompt now asks for two meaningfully different complete routes with compact matrices, not two nearly identical copies. Retest **only English** to avoid repeating passing Telugu/Hindi calls; the revised prompt is limited to the explicit comparison-table contract. Keep the duplicate rejection unchanged.

## Dec 27, 20:53 IST — targeted English round 4

- [One-call English workflow](https://github.com/aadivsaaho/karya-agent/actions/runs/52129560684), exact 9e176ee: provider returned two distinct Markdown artifacts with actual pipe tables and supplier checklists. Automated test PASS: all three languages now have passing automated cases across rounds. However manual review found the English options still conflated a purchase decision deadline with delivery timing, and option 2's table lacked quote-comparison columns. User explicitly values accuracy: keep release on hold despite automated green.
- Total live calls: 10 for this sprint, no purchases and no identical automatic retry. Next fix: explicitly identify decision-only deadline (narrow English rule); keep delivery timing unknown and separate; reject an unsupported link between delivery and decision deadline, with regression from actual observed phrasing. Require actual side-by-side table columns in prompt. Retest English only. Telugu and Hindi's prior non-table inputs do not trigger this narrow English deadline gate.
