# KARYA final demo evidence — 28 December 2026

## Reproducible artifacts

- [Final video](KARYA_Final_Demo_Dec28.mp4): H.264, 1920×1080, 24fps, yuv420p, silent with English captions; 76.958 seconds, 1,882,011 bytes. SHA-256: `2a608ac0c07fee3b80624d39b0498101e2bf90261c49e331251eda91a2337cc4`.
- [Actual hosted translated Telugu PDF](KARYA_Live_Telugu_Workshop_27a7eba.pdf): A4, 1 page, 157,072 bytes. SHA-256: `c0089d5907d9043bd2c2a1b81a0bf5f4d150bcc5197973e29502de5b54bee39c`.
- [Existing original workshop Markdown](KARYA_Local_Demo_Agenda.md): 331 bytes, SHA-256 `066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1`. The older matching audit is a separate deterministic original run, not the actual new translation audit.

## Path 1 — actual browser recording, no credits

The released executable is [`27a7eba879ce71c03b6ad236bb536bfa912a96eb`](https://github.com/aadivsaaho/karya-agent/commit/27a7eba879ce71c03b6ad236bb536bfa912a96eb), with [PR #29](https://github.com/aadivsaaho/karya-agent/pull/29) and [accepted full no-credit CI](https://github.com/aadivsaaho/karya-agent/actions/runs/52260522786). The isolated [recording workflow](https://github.com/aadivsaaho/karya-agent/actions/runs/52271130968) runs the exact same application source through the deterministic no-key public demo server on an isolated loopback browser. Only evidence tooling was added on its separate branch; no application files or provider calls changed. The capture runner has no Sarvam key and asserts all browser requests are loopback/data/blob.

The actual 53.88-second recorded browser flow shows:
- Welcome carousel with detailed examples and actual Telugu/Hindi native-script / Roman switching.
- Example prefill and typed review checkbox; new fictional workshop task explicitly confirms details.
- Three distinct fixed-draft previews, approval of the 45-minute workshop agenda, four export actions, direct PDF download, grounded next action, and the original technical receipt.
- The downloaded original Markdown matches the SHA-256 above. The separately captured local direct A4 PDF SHA-256 is `b5bbaf234a14efdf44a6bb4f2313d0bafabad5282bbd163837a87a75015267f4`.
- Raw browser recording SHA-256: `9524f24cd551d52e494994ba93142620eeb2c52e45cc17585f83abd6efff8dc0`. The CI artifact was retrieved and its ZIP digest verified as `c6036161644684a4910aa7c07599608e61d64079018be29682ddcfcbbc7c2b2c`; the short-lived artifact is not required to view the durable final video.

Video assembly adds an opening title, English captions outside the browser content, and two separately labeled frames of the actual translated PDF, using a full-page render and a zoomed crop. It does not simulate interactions or generate model output. Full final MP4 decode passed; decoded frames were visually inspected across the welcome, native/Roman UI, task, choices, review, saved result, next action, receipt and actual PDF sections.

## Path 2 — real hosted provider result, existing evidence

On 28 December 2026 at 14:33 IST, the actual PythonAnywhere release `27a7eba` successfully translated the approved fictional English workshop to Telugu through the live result-language action. The original 331-byte receipt remained intact, the comparison was reviewed, and the actual translated PDF above was downloaded and visually inspected. The output preserved Saturday, 15 beginners, free access, 5+10+20+10 = 45 minutes, unconfirmed venue and the grounded next step. One targeted existing-credit hosted call succeeded after the prior formatting-only failure was diagnosed and repaired; the video did not invoke that provider again.

The fixed workshop is intentionally deterministic, not a fresh live AI plan. The actual hosted translation PDF is separately labeled, not a staged live-call recording. Earlier actual 105B + Prism and controlled synthetic Saaras/Bulbul pipelines are linked in the README; independent natural-speaker microphone validation remains pending. No external action or real-world task completion is claimed.
