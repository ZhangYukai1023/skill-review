---
name: skill-review
description: Review Codex skills for correct structure, triggers, instructions, resources, safety, and usability. Use when auditing a new or revised skill, validating it before release, or diagnosing poor triggering or inconsistent behavior.
---

# Skill Review

Audit a skill as both a package and an instruction system. Cite evidence and recommend minimal fixes.

## Workflow

1. Run the structural checker when a skill directory is available:

   ```bash
   python3 <skill-review-dir>/scripts/review_skill.py <target-skill-dir>
   ```

2. Read `SKILL.md`, its required resources, and [references/review-rubric.md](references/review-rubric.md). Apply every relevant check; mark unavailable evidence `not assessed`.
3. Test the description with one positive, one negative, and one boundary prompt.
4. Trace instructions to observable behavior. If length or complexity warrants multiple steps, verify each step's input, output, validation, and handoff; record observed errors and proven resolutions.
5. Flag contradictions, missing prerequisites, unsafe authority, and unverifiable requirements. Report findings without editing the target unless the user asks for fixes.

Do not treat a structural pass as a clean review. Distinguish defects from preferences, require concrete impact, and do not penalize absent optional resources.

## Severity

- `critical`: unsafe, unloadable, or materially harmful.
- `high`: core workflow broken, common misrouting, or required resource missing.
- `medium`: ambiguous, brittle, wasteful, or hard to verify.
- `low`: localized clarity or maintenance issue.

## Report Format

Start with `pass`, `pass with improvements`, or `fail`. List findings by severity with evidence, impact, and minimal fix. Then include trigger tests, passed checks, unassessed checks, and at most five priority actions. For multi-step skills, add a step contract table and an error log as defined in the rubric. State explicitly when no findings exist.

## Fix Mode

Preserve scope, change only files required by accepted findings, rerun structural and target-provided validation, then report changes and remaining risks.
