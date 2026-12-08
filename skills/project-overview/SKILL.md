---
name: project-overview
description: >
  Reconstructs what is going on across selected projects, folders, repositories
  or other efforts from documentation, plans and available agent sessions
  (including Codex and Claude). Writes an overview of purpose, overall progress,
  recent changes, current work, next steps, decisions and uncertainties. Use when
  the user asks for a project overview, a roundup across projects, what has been
  going on in a folder, or to catch up after time away. Supports non-code work
  and folders containing several distinct efforts. For a continuation prompt
  to start another agent session, use a session handoff instead.
license: MIT
metadata:
  version: "0.1.0"
  author: "Guillaume Picard"
---

# Project overview

Give the user enough context to understand the work and its trajectory after
time away. Explain what it is, how it reached its current state, what is
happening and what needs attention. A list of commits or a continuation prompt
does not meet this purpose.

## Choose the scope

If the user specifies paths or a clear project, use them. Otherwise discover
likely groups of project folders using the working directory, its immediate
surroundings and available project/session indexes. Start with shallow listings;
do not recursively search the whole machine. Show a short selection with paths,
examples and approximate project counts, and ask which group to review or
whether the user has a specific folder or project in mind. Wait for the answer
before reading project contents and sessions in depth. If discovery is
unavailable, ask for a starting location.

Within the selected scope, identify meaningful projects or distinct efforts.
A work folder might contain a code repo, research and an event plan. A project
can span several folders; several subfolders can belong to one project. Use
documents and session context to understand these relationships. Git boundaries
are evidence, not the definition of a project. Group worktrees of the same
project together, preserving relevant differences. If an ambiguous grouping
would materially change the overview, ask; otherwise state the grouping used.
Backlog issues and tasks normally belong within their project's overview.

## Reconstruct the context

Read [references/evidence.md](references/evidence.md) for documentation and
session discovery, attribution and reconciliation.

Use all relevant kinds of documentation, including plans, briefs, meeting notes,
research, decisions and previous overviews, as well as available agent sessions.
Sessions are essential: actively look for them even when git and docs appear
complete. Include discoverable sources beyond Claude and Codex; do not claim
that every platform or session was accessible. Follow links and older evidence
when needed to recover purpose, major decisions or unfinished work. Start with
recent activity, but do not impose a recent-only window on the overall story.

Where applicable, inspect current git state, meaningful diffs, branches and
worktrees. Consult relevant connected issues, PRs or other work records when
available and useful. For non-code work, use document contents, revisions and
session activity. An mtime alone is weak evidence of meaningful progress.

Reconcile claims against artifacts. An assistant saying it finished something
does not establish that it works; a plan is not completed work; an old next step
may have been superseded. Preserve the distinction between observed facts,
recorded intentions and your interpretation or recommendation. Explain material
contradictions rather than silently choosing one version.

Report only. Do not execute next steps, edit project plans, change git state,
run project code or tests, or install dependencies to produce an overview. Cite
existing verification with its date and limits. Avoid exposing secrets or
unrelated private session content in the note.

## Write the note

Start with a short summary that makes the selected scope understandable at a
glance. For multiple projects, provide a compact index or comparison when useful,
then a fuller account of each. For one project, go straight into its story.
Scale the detail to the work; do not give every project equal space merely for
symmetry.

Cover the following without forcing empty headings or a fixed template:

- **Purpose and background.** What the project or effort is about, who or what
  it serves, its intended outcome and necessary background. Explain unfamiliar
  names and terminology so the note stands on its own.
- **Overall progress.** What has been accomplished across its life, major
  milestones and the decisions that shaped the current direction. Describe
  outcomes rather than enumerating every edit.
- **Recent developments.** What changed, was learned or shifted recently, with
  a stated period. If an earlier overview exists, explain meaningful changes
  since then after checking them against fresh evidence.
- **Current work.** What is underway, incomplete, interrupted or waiting; where
  execution stands relative to the plan. Distinguish intended status from what
  can actually be established.
- **Upcoming steps.** Recorded current and next steps, their sequence or
  dependencies and why they matter. Make the immediate restart action concrete
  when evidence supports it. Label recommendations and avoid inventing intent.
- **Decisions and uncertainties.** Open questions, blockers, conflicting
  evidence, assumptions and choices requiring the user's attention. Include
  options or a recommendation when useful, without inventing urgency.
- **Other necessary context.** Constraints, commitments, abandoned approaches
  and their reasons, dependencies on other efforts, or anything else needed to
  understand the situation.

The Hemingway bridge principle is useful for upcoming steps: preserve where
the work left off and a clear place to restart. It is only one part of the
overview. Do not turn the note into instructions for a replacement agent.

Use plain explanatory prose with lists or tables where they help scanning.
Include a checked-at date, relevant activity dates and concise source links
near important claims. Keep evidence sufficient to revisit a conclusion without
dumping transcripts or command output. Say when purpose, progress or next steps
cannot be established. No recent activity does not imply abandonment or completion.
End with a brief coverage note naming the documentation, session sources and
other records actually checked, plus material gaps.

## Review and save

Before presenting, check that a reader can understand each project without prior
chat context, that plans have not become accomplishments, and that suggested
next steps are identifiable as suggestions. Check that the overall history is
covered as well as the latest activity.

Present the completed note in chat, then ask where to save it. Suggest a dated,
descriptive Markdown filename in the user's Downloads folder, such as
`~/Downloads/project-overview-YYYY-MM-DD.md`. Downloads is a proposed default,
not permission to save before the user answers. If a destination was already
specified, save there without asking again. Avoid overwriting an existing note
unless requested; use a distinct filename instead. Honor the environment's
actual write permissions and report any failure to save.

For now the deliverable is a readable note. Create an HTML dashboard, persistent
overview system, scheduled refresh or notes inside each project only if requested.
