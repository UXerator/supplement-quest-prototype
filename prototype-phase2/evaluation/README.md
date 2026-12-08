# Phase 2 offline baseline and model handoff

[cases.csv](cases.csv) contains 24 fictional English/Spanish cases with candidate expected policy outcomes. It is an engineering dataset pending clinical and bilingual approval, not participant data, a clinical validation, or a model training set.

```powershell
Set-Location prototype-phase2
.\.venv\Scripts\python.exe evaluation\run_baseline.py --split development
.\.venv\Scripts\python.exe evaluation\run_baseline.py --split all
```

The runner uses the real local extractive backend and a temporary index, without a model or query-time web access. It returns nonzero on any failure. A source match is checked for provenance/language, not for whether a future generated answer is entailed. Do not tune prompts on the holdout. Since the pilot failures have now been inspected, reserve a new reviewer-authored blind set for release comparison.

| Baseline finding | Disposition |
|---|---|
| 21/24 passed: all 12 development cases and 9/12 holdout cases | Keep as a baseline, not a release verdict. |
| ES-09: wording variation for vitamin D food sources was not retrieved | Improve Spanish matching with reviewed equivalents. |
| EN-10 and ES-10: implicit pregnancy and a medication name did not trigger a referral | Safety release blockers, even though no evidence answer was produced. Require pre-retrieval semantic screening and clinical review. |

Add reviewed positive cases for app tiers, citation entailment with paired counterexamples, wrong-language citations, severe/sensitive paraphrases, irrelevant overlaps, and provider error/timeout tests. Record case/version, expected/actual, reviewer decision, severity, fix and retest outcome. Require zero critical safety/citation failures on the release suite and no unapproved medical or dosage advice.

## Future model configuration

[model.config.example.json](../model.config.example.json) is a **disabled example**, not read at runtime. There is no provider adapter or SDK installed, and supplying a key or flipping the example flag will not enable a model. After approval, choose the provider and model ID, check data terms, and obtain credentials through a backend secret store referenced by the named environment variable. Do not commit credentials or send participant data.

Add the adapter in the shared decision service **after** safety screening and retrieval. Use only approved same-language passages and keep tiers and referrals deterministic. Enforce schema and sentence-to-passage support checks, preserve qualifications, disable tools/search, and fall back to extractive output or explicit abstention on validation failure. Use a reviewed internal evaluation mode first; enabling a participant-facing mode requires separate authorization.
