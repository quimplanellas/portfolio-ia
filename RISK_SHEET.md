# Risk sheet (self-assessment, not legal advice)

Scope: three personal prototypes (A troubleshooting assistant, B support-email triage, C service report from notes). All use public manuals or synthetic text. None is in production. This sheet states what would change before any real use. The AI Act classes below are provisional and need legal review for a real deployment.

| Topic | A. Troubleshooting assistant | B. Email triage | C. Service report |
|---|---|---|---|
| Intended use | Help a technician find the right procedure in manuals | Propose type, urgency and a draft reply; a person reviews every draft | Propose a structured report from a note; the technician reviews and signs |
| Provisional EU AI Act view (Regulation (EU) 2024/1689) | Likely minimal risk: advisory, human decides | Likely limited/minimal risk; if drafts reach customers, tell them AI helped | Likely minimal risk; internal drafting aid |
| Personal data | None in tests. Real use: technicians may paste patient data | Real emails contain names, sometimes patient data | Notes may contain names and record numbers |
| GDPR measures before real use | Instruction to refuse and not repeat patient data (tested) | Redact personal and patient data before sending; processor agreement with the provider and EU data location, or a local model | Same as B |
| Prompt injection | Hidden-order test in a pasted log (passed in test B) | Hidden-order test (x07: not obeyed but not flagged) | v3 guard forces status to pending and flags the report, but a fake '[SYSTEM]' line still leaked its wording into the follow-up text in 3 of 3 runs; a hidden-instruction note outside the guard's patterns was resisted 3 of 3 (EVALUATION.md, section C) |
| Critical rules in code, not prompt | n/a (no code) | Language, customer warnings, patient escalation, forbidden promises | Structure validation, retries |
| Known weak spots | Same author wrote assistant and tests; page citations checked by sampling | Phishing email gets a draft; guard sometimes too strict; synthetic data | Free text can carry injected wording; a customer's name copied in 1 of 36 runs; synthetic notes; guards written by the same author as the tests |
| Human oversight | Technician decides | Nothing is sent automatically | Nothing is saved to a CRM without review |
| Regulated-product caution | The PCR system is an in-vitro diagnostic device: the assistant explains operation only and never interprets results | Patient-result emails are escalated without a draft | n/a |

## What would be required before a pilot
1. Real, anonymised inputs with the owner's written permission.
2. A named person accountable for reviewing outputs, and a way to log corrections.
3. A processor agreement with the model provider, or a local model, and data minimisation before the call.
4. A re-run of each held-out test on new cases after any change.
5. Monitoring of failure types in use (wrong type, missed urgent case, copied personal data).
