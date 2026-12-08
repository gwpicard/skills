# Skill Lab plugin migration

Skill Lab 0.1.0 is a local skills-and-tools plugin with one canonical skill under plugins/skill-lab. Existing legacy guidance is not maintained in parallel.

- The authoring entry point remains only as an explicit-invocation migration shortcut for one release; it cannot invent a successful handoff when the plugin is missing.
- eval-skill and skill-ops are removed from active discovery. General evals, make-prompt and be-bitter remain separate.
- history/legacy-sources.tar.gz contains the retired instructions, resources and scripts, including originally untracked work. It contains no evaluation session logs. The full pre-migration working snapshot, including private planning context, was also saved outside the repository in a temporary backup.
- Old evaluation assessments retain their historical source paths and identities. They are not scores for the newly packaged plugin.
- Reusable evidence/pilot/experiment scripts live inside the plugin. Maintainer run_pilot.py is a compatibility wrapper selecting this repository's cases; it does not duplicate execution code.
- The recent scratch Claude harness changed during implementation. Its newer placeholder fact logging was inspected; only applicable mechanisms were adapted. Its private tasks and raw logs were not copied into the package.

The plugin is installed and inspected in temporary host profiles to avoid disrupting active user sessions. Reloading or installing it in an ordinary profile is a separate host action, with recipes in the plugin README. No publication or push is performed.
