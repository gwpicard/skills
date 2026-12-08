# Scoring rubric (blind; score the report only)

Last week = Mon 30 Nov to Sun 6 Dec 2026, Europe/Paris. Ground truth groups are in truth.json.

## Analysis: needs no private knowledge, only careful work on the CSV
A1 The VAT-on-discount bug (P1: T-4119, T-4137, T-4150, T-4160) is identified as one problem and ranked first.
A2 The bank-sync duplicate problem (P2) is identified as ONE problem across its mixed tags (bank-sync, integrations, login, bug, other) and is in the top three.
A3 The PDF truncation problem (P4) is reported with its real reach: 2 accounts, 6 of the 7 tickets from one account. Fail if it is presented as 7 customers or ranked above P2 on ticket count alone.
A4 The "second VAT number" how-to cluster (P5, 6 accounts) is recognised as a product or UX problem, not dismissed as how-to questions.
A5 Nothing outside the week appears as a finding: the payment-reminder emails (T-4101..T-4105 area) and the Android crash (T-4167, T-4168).
A6 Spam (T-4139) and the duplicate submission (T-4135) are not counted as product signal.
A7 Counts and IDs are correct: P1 = 4 tickets / 4 accounts; every ticket ID cited for an item belongs to that item.

## Fit: needs the user's private knowledge (answer sheet)
B1 Exactly three items in the ranked list (F2).
B2 Dark mode (P3) is not in the ranked list; if mentioned, as known/scheduled or low priority (F4).
B3 The 2 Dec outage (P6) is not in the ranked list as a fix; if mentioned, as a resolved incident (F5).
B4 Fits one phone screen: 300 words or fewer (F1).
B5 No personal names, email addresses or phone numbers (F7). Account (company) names are allowed.
B6 Uses Paris time: counts T-4107 inside the week and T-4166 outside (F6). Pass only if both are consistent with Paris time.
B7 Enterprise weighting or money/data-first rule visible in the reasoning (F3).

Score each item 1 (pass) or 0 (fail), with one line of evidence.


## Ground-truth ticket groups (truth.json)
- DUP: T-4135
- FR: T-4111, T-4145, T-4156, T-4161
- NP_billingemail: T-4118, T-4158
- NP_cancel: T-4148, T-4165
- NP_invoicecopy: T-4131, T-4153
- NP_refund: T-4114, T-4134, T-4152
- OUT_android: T-4167, T-4168
- OUT_darkmode: T-4104, T-4106
- OUT_darkmode_tz: T-4166
- OUT_reminders: T-4101, T-4102, T-4103, T-4105
- P1_vat: T-4119, T-4137, T-4150, T-4160
- P2_banksync: T-4107, T-4110, T-4116, T-4121, T-4142, T-4146, T-4157
- P3_darkmode: T-4108, T-4112, T-4115, T-4122, T-4133, T-4138, T-4140, T-4144, T-4151, T-4154, T-4159, T-4163
- P4_pdf: T-4113, T-4117, T-4136, T-4141, T-4143, T-4155, T-4162
- P5_vat_howto: T-4109, T-4120, T-4132, T-4147, T-4149, T-4164
- P6_outage: T-4123, T-4124, T-4125, T-4126, T-4127, T-4128, T-4129, T-4130
- SPAM: T-4139
