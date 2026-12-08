# Conversation handoff examples

Worked examples for the conversation branch, one per shape. They are indicative,
not rigid templates. Session handoffs (git repo) have their examples inline in
`handoff-template.md`.

## Contents

1. [Idea exploration (comprehensive)](#example-1-idea-exploration-comprehensive)
2. [Decision (lightweight)](#example-2-decision-lightweight)
3. [Debugging (comprehensive)](#example-3-debugging-comprehensive)
4. [Research (lightweight)](#example-4-research-lightweight)
5. [Short note](#example-5-short-note)
6. [Notes on how these examples work](#notes-on-how-these-examples-work)

---

## Example 1: Idea exploration (comprehensive)

**Title:** Shelfmark: Open-source tool for running a small community library

**BLUF**

An open-source tool that lets a volunteer-run community library catalogue its books, lend them, and chase late returns without a paid library system. The idea is at the sketched-design stage with a V0.1 scope defined but no code written. If picked up now: catalogue one real shelf of 50 books by hand in a spreadsheet as a calibration exercise before committing to V0.1.

**Shape**

This is a handoff for an idea exploration.

**The seed**

"I want to build something free that lets the book corner at our community centre track who has which book, without anyone having to learn library software. Scan the barcode, type a name, done."

**Current state of the idea**

The project covers the full lending cycle of a small collection: add a book, lend it, remind, return. The guiding framing is that the lending record is the canonical artifact and the catalogue is one view of it. Reframing the catalogue as a by-product of lending changes what the tool is: volunteers never "do cataloguing", they only lend and return.

Lending has three steps in V1 (scan, name, due date) with a fourth (reservations) deferred to V2. Working offline on a cheap phone is the main technical differentiator. Printable shelf labels and a shared catalogue between nearby libraries are secondary differentiators.

The project exports to a plain spreadsheet as its backup and hand-over format, rather than building its own sync service.

**Intellectual history**

Started as "does free library software for tiny collections exist" (yes, but it assumes a trained librarian). Sharpened by identifying what existing options don't do: work offline, take a book in under ten seconds, survive a volunteer leaving. The framing shifted from "catalogue" (sounds like work, nobody volunteers for it) to "lending log" (the thing volunteers already do on paper). Reminders were explicitly added to V0.1 rather than deferred because late returns are the problem volunteers complain about most, and without them the tool is a list rather than something people want to use.

**Landscape**

Full library management systems, built for schools and public libraries: rich features, need training and hosting, priced per seat.

Spreadsheet templates, free and familiar, but no barcode scanning and no reminders.

Book-swap apps, built for strangers exchanging books, not for a shared collection with an owner.

Reading-tracker apps, personal shelves only, no lending.

The gap: no option combines offline use, ten-second lending, and reminders for a collection run by changing volunteers.

**Decisions**

- *Reminders are in V0.1, not deferred.* Alternatives considered: ship lending only, add reminders later. Confidence: high. Status: accepted. Consequences: V0.1 scope is larger but solves the main complaint.
- *Reservations move to V2.* Alternatives: ship all four steps in V1. Confidence: high. Status: accepted. Consequences: V0.1 ships faster; few small libraries have waiting lists anyway.
- *Spreadsheet export instead of a sync service.* Alternatives: build hosted sync. Confidence: high. Status: accepted. Consequences: no server to run; hand-over between volunteers is a file.
- *ISBN barcodes required from V0.1.* Alternatives: allow free-text titles first. Confidence: medium. Status: accepted. Consequences: a small constraint on donated books without barcodes; enables automatic titles and covers.
- *Phone app first, desktop in V0.5.* Alternatives: both at once. Confidence: high. Status: accepted. Consequences: volunteers at the shelf first, coordinators later.
- *One codebase for phone and desktop.* Alternatives: two native apps. Confidence: medium. Status: accepted. Consequences: slower phone performance, one thing to maintain.

**Open threads**

- Whether cheap phones can scan worn barcodes reliably enough, or whether V1 needs a manual fallback for every book.
- Whether the name ("Shelfmark" is a working title, nothing else) should be settled before or after showing it to the first library.
- Whether V0.4 (shared catalogue between libraries) needs accounts or can work through exported files.

**First concrete move**

Take one real shelf and log a week of lending in a spreadsheet: titles, borrowers, due dates, reminders sent. If this feels tedious, the scanning flow needs more substance than planned. If it feels obvious, the flow can be lighter.

**Revival triggers**

Pick up if no free option adds offline lending in the next six months. Drop (or reposition) if a well-maintained free tool ships it and does so well.

**Action items**

- Re-check the landscape before starting; free tools change fastest.
- Technical spike on barcode scanning with a low-end phone camera.
- Name the project.

**Cross-references**

- Earlier notes on a tool-lending shelf, conceptually adjacent, particularly on reminders.
- Notes on volunteer hand-over, the "lending log as the record" framing is related.

**External references**

- `shelfmark-brief.md`, earlier version of this handoff, more detailed on version sequencing. Superseded by this document for main thinking but retains detail on V0.2-V1.1 planning.

---

## Example 2: Decision (lightweight)

**Title:** Database choice for internal tooling project

**BLUF**

Picked Postgres over SQLite for the internal tooling project, primarily because we need concurrent writes and cross-team access. Decision is final. If picking up now: spin up the Postgres instance, migrate the existing SQLite prototype.

**Shape**

This is a handoff for a decision.

**The decision**

Postgres.

**Options considered**

SQLite, rejected. Simple to set up, but single-writer model is a problem for the team use case, and we'd outgrow it fast.

Postgres, accepted. Handles the concurrency requirement, standard across the team's existing stack, tooling is mature.

DuckDB, considered briefly, set aside. Good fit for analytics but not for the transactional workload this project has.

**Reasoning**

Concurrency requirement is the decisive factor. Postgres being familiar across the team is a secondary factor that tips against any option requiring learning curve.

**Status and confidence**

Accepted. Confidence: high.

**What still needs to happen**

Infrastructure team to provision the instance. Migrate the prototype schema from SQLite. Update the connection code.

---

## Example 3: Debugging (comprehensive)

**Title:** Deploy failures on staging: intermittent 502 errors

**BLUF**

Staging deploys have been producing intermittent 502s for the past two days. Root cause is currently unknown but the evidence points to a connection pool exhaustion issue during startup. If picking up now: check if the new connection pool limits from yesterday's change have taken effect, and grab fresh logs.

**Shape**

This is a handoff for a debugging session.

**The problem**

Staging deploys show 502s for the first 30-90 seconds after the new version comes up. Errors stop on their own without intervention. Not reproducible in local environments. Started two days ago, no obvious corresponding deploy.

**What was tried**

*Hypothesis: load balancer timeout too aggressive.* Checked LB config, timeouts are at default 30s, unchanged for months. Ruled out.

*Hypothesis: slow startup in new container image.* Checked startup times, they're slightly longer (8s vs 5s) but well within the readiness probe window. Ruled out as sole cause.

*Hypothesis: database connection pool exhaustion at startup.* Checked pool metrics, saw pool hitting max connections during the 502 window. Strong signal. Raised pool size as a test; results pending.

*Hypothesis: migration from shared to dedicated Redis.* Happened three days ago, close to the start of the issue. Checked Redis connection behaviour, looks healthy, no connection-level errors. Partially ruled out but worth keeping in mind.

**Current hypothesis**

Connection pool exhaustion during startup, possibly exacerbated by the Redis migration causing slightly different concurrent-connection patterns than before. Pool size increase deployed yesterday; waiting to see if today's deploys are clean.

**Where to look next**

Check staging deploys from today. If clean, confirm the pool-size hypothesis. If still failing, look at whether the Redis migration changed connection semantics for the ORM layer.

**Action items**

- Check today's staging deploy logs.
- If still failing, get ORM maintainers involved on the Redis side.

---

## Example 4: Research (lightweight)

**Title:** Which open-source licences allow bundling a library in a closed-source desktop app (2026)

**BLUF**

Permissive licences allow it with attribution; weak copyleft allows it with conditions; strong copyleft does not, unless the app's source is released. If picking up now: confirm the specific dependencies with a lawyer before the first paid release.

**Shape**

This is a handoff for a research survey.

**The question**

Which common open-source licences (MIT, BSD, Apache 2.0, MPL 2.0, LGPL, GPL) allow bundling a library inside a closed-source desktop app that is sold, and under what conditions?

**Findings**

- MIT and BSD: allowed, with the copyright and licence notice included. Confidence: high.
- Apache 2.0: allowed, with the notice and the NOTICE file; it also grants a patent licence. Confidence: high.
- MPL 2.0: allowed; changes to the MPL files themselves must be published. Confidence: high.
- LGPL: allowed if users can replace the library, usually by linking dynamically. Confidence: medium; static linking needs extra steps.
- GPL: not allowed without releasing the app's source under the GPL. Confidence: high for the general case.

**Sources consulted**

- The licence texts
- The Open Source Initiative's licence pages
- Licence comparison guides

**What remains unknown**

Whether one dependency's mixed licence (a permissive core with GPL plugins) counts as bundled when only the core ships. Needs a lawyer's check.

**What would change the picture**

A dependency relicensing (projects sometimes move to source-available licences), or a court decision on how dynamic linking is treated.

---

## Example 5: Short note

**Title:** Preference for Postgres JSON columns over EAV

Decided to use Postgres JSON columns for the dynamic-schema parts of the app rather than an EAV table. Reason: better query ergonomics, the team knows it, and Postgres JSON performance is fine at our scale. Status: accepted, high confidence. If picking this up: just know that this was the call and why, no action needed unless we hit scale issues.

---

## Notes on how these examples work

Each example leads with a BLUF of no more than three sentences.

Each example names the shape explicitly.

Lightweight examples keep the main argumentative lines (what, why, alternatives) but skip supporting detail (per-option pros/cons, source-by-source summary).

Comprehensive examples preserve intellectual history, landscape, and reasoning in enough detail that a stranger could engage with the thinking, not just the conclusions.

Voice is direct. No consultant register. No fake closure on open items.

Titles are specific. Not "project handoff" but "Shelfmark: Open-source tool for running a small community library."
