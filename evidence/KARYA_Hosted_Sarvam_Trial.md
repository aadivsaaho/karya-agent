# KARYA — Hosted Sarvam trial verification

**Date:** December 27, 2026 (IST). **Host:** [KARYA HTTPS demo](https://aadivsaaho.pythonanywhere.com/). **Code:** `403088d377591cf7cc307ff4a9455fc26596f1a1`; [no-credit CI](https://github.com/aadivsaaho/karya-agent/actions/runs/52076159030).

A controlled, synthetic-input smoke test against the deployed HTTPS service, using the actual Sarvam APIs. No API credential, personal data, or audio is included here.

| Check | Observed result |
|---|---|
| 105B planning | HTTP 200, two strategy options, valid audit chain |
| Prism independent review | Present; no fallback warning |
| Bulbul | HTTP 200, returned spoken-reply audio |
| Saaras | HTTP 200, transcribed a short synthetic Bulbul clip; 137 transcript characters |
| Quota | Each model started at two remaining attempts in a new session and reported one remaining after the smoke test |
| HTTPS / health | HTTP 200; the private setup endpoint closed after key storage |

This is evidence of real deployed provider connectivity, not a claim that a natural-language/accent test or first-time-user study has been completed. Earlier no-key browser tests confirmed actual approval, downloads and audit verification. For a fair evaluation, choose the explicitly labeled live mode while the quota lasts; the separate no-key demo remains available without inference charges. The trial is capped by the application's conservative shared reservation and per-session limits, not a provider-enforced spend limit.
