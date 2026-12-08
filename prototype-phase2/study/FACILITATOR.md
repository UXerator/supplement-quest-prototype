# Phase 2 facilitator packet

**Status:** Internal rehearsal only. Do not recruit or enroll until your lead partner and study lead have approved the protocol, participant information and consent, recruiting materials, handling of withdrawals, and access/retention rules. Confirm challenge requirements and any applicable ethics determination with the responsible organization.

## What to prepare

- Aim for 20–40 adults across both target audiences: young adults aged 18–35 and adults making food and supplement decisions on a constrained household budget. Work with the community partner to include both English and Spanish participants and reduce access barriers. Have the partner handle eligibility and recruitment separately; do not enter eligibility details in this app.
- Confirm supported devices, browser and language. Prepare a private test device or approved connection, accessible instructions and a clean browser session. Give participants an approved contact for questions or withdrawal. Retain the approved consent record, if needed, separately from coded responses.
- Use the survey at `/phase-2-survey` (`?lang=es` opens in Spanish). Read the current rehearsal text but **replace** it with approved participant information/consent before real use. Select one survey language before starting; keep it consistent. Do not describe the draft Spanish questionnaire as validated.
- Assign one facilitator and, if available, one observer. Keep the answer key below out of participants' view. Set up an access-controlled folder for rehearsal exports. Do not email them or store them in the repository. Avoid public social posting and screenshots containing participant information.

## Moderator text to review

**English:** “We are testing the app, not you. There are no grades. Please use only the made-up questions we give you. Do not enter names, medications, or anything about your own health. You can stop at any time. Tell me if something is unclear or doesn't work.”

**Español:** “Estamos probando la app, no a ti. No hay calificaciones. Usa solo las preguntas ficticias que te damos. No ingreses nombres, medicamentos ni información sobre tu propia salud. Puedes parar en cualquier momento. Dime si algo no está claro o no funciona.”

## Run a session (about 20–30 minutes)

1. Read the study information. Get the applicable consent **before** proceeding. If the person declines or stops, do not export an incomplete survey. Do not explain quiz answers.
2. Before opening the app, have the person complete the three knowledge items and the confidence item.
3. Keep the survey open; do the fictional tasks in a second tab. Observe source-link discovery, card save/reopen, the share **preview** after the Decision Card, and locating the exercise sheet in the selected language. Do not activate native sharing. Record if a task was independent, needed help, was not completed, or was not attempted. Offer the same neutral prompt if needed: “What would you try next?” / “¿Qué intentarías ahora?”
4. Return to the survey for identical knowledge/confidence items, simulated choice, save self-report, intention, and all ten SUS items. Avoid coaching; collect usability feedback separately after completion using non-identifying defect categories. Close the task tab and clear the survey when finished.
5. At the final step, download the local rehearsal JSON, record its random code on the observer sheet if needed, and clear the tab. Code alone does not make an export immune to re-identification; never link it to recruitment records or real health information.

Observer template (copy into the approved research folder, not this repo):

```csv
session_code,language,source_found,card_saved,card_reopened,share_preview_found,exercise_sheet_found,barrier_category
```

Use the approved retention schedule and withdrawal rules, including exports, browser downloads, shared-drive copies and backups. Tab reset does not delete downloaded files. The app does not upload questionnaire answers; fictional claim checks use the app backend. Audit the selected host's request/access logs and disable unnecessary analytics or logging before enrolling.

## Scoring and reporting

- **Knowledge:** correct keys are yes (magnesium foods), yes (fortified vitamin D foods), no (missing evidence does not prove a claim false). Report the paired percent correct before/after, the percentage-point change, and (if baseline is nonzero) relative change separately. The repeated items can cause a practice effect; this isn't a controlled effectiveness study.
- **Confidence:** paired 1–5 change; report distribution and n. State whether a target uses scale-point change or relative change. Confidence is not accuracy.
- **Choice, intention and notebook:** report the share choosing to pause and verify in the fictional task, intention scores, and observed saves separately from self-reported saves. A one-session study does not measure real purchases or later reuse. Measure actual return use only under a separately approved follow-up.
- **SUS:** odd items `answer − 1`; even items `5 − answer`; sum × 2.5. Compare complete-case group mean with target ≥70; the score is not a percent. Keep draft Spanish results separate and do not compare or pool them as validated SUS scores. Before real study, adopt and document an appropriate [validated Spanish instrument](https://doi.org/10.2196/21161) with its correct wording and attribution. English SUS source: John Brooke, *SUS: A Quick and Dirty Usability Scale* (1996).
- Report sample composition in broad non-identifying groups, completion/dropout/missingness, assistance, issues and changes informed by partner feedback. Do not claim phase eligibility from a rehearsal.
