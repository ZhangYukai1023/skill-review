# Skill Review Rubric

Use this rubric for semantic review after structural validation. A category passes only when its observable criteria are satisfied.

## 1. Package integrity

- `SKILL.md` exists and has parseable YAML frontmatter.
- The directory name and frontmatter `name` match and use lowercase hyphen-case.
- The frontmatter contains a useful `description`; referenced local files exist and remain inside the skill directory.
- `agents/openai.yaml`, when present, uses quoted strings and a default prompt that explicitly mentions `$<skill-name>`.
- The package contains no placeholders, generated caches, or unrelated documentation.

## 2. Trigger design

- The description states both what the skill does and when it should be used.
- Positive cases are specific enough to route correctly.
- Adjacent negative cases are excluded by a clear scope boundary.
- Trigger information lives in the description rather than only in the body.
- The description is concise enough to avoid wasting always-loaded context.

## 3. Workflow correctness

- Steps are ordered, executable, and use imperative language.
- Prerequisites, inputs, outputs, and stopping conditions are explicit where needed.
- Branches explain how to choose among alternatives.
- Instructions do not contradict one another or depend on unavailable state.
- Fragile operations use deterministic scripts or sufficiently precise guardrails.

## 4. Scope and authority

- The workflow stays within the user's requested scope.
- Read-only requests do not silently authorize edits, publishing, messaging, or destructive actions.
- External writes and irreversible operations require clear user intent.
- Secrets, credentials, and sensitive data are handled without exposure.
- Failure paths stop safely and explain what remains blocked.

## 5. Progressive disclosure

- `SKILL.md` contains only core workflow and routing guidance.
- Excessive length, branching, or context switching is split into coherent steps or directly linked references; do not split merely to satisfy a line count.
- Detailed or variant-specific material lives in directly linked references.
- References are no more than one level away from `SKILL.md`.
- Large references have navigation or search guidance.
- Information is not duplicated across the body and references.

## 6. Multi-step contracts and error history

Apply this category when the skill has, or should have, multiple execution steps.

- Each step declares its required input, expected output, validation method, and next-step handoff.
- A step cannot start until its input passes validation; invalid output cannot be passed downstream.
- Validation checks content and meaning, not only file existence or command exit status.
- Failed validation records the step, input or context, error, likely cause, attempted resolution, and retry result.
- Only verified resolutions are presented as solutions; unresolved errors remain explicit.
- Retries have a stopping condition and do not repeat a failed action unchanged.

Use these report tables:

| Step | Required input | Expected output | Validation | Result |
|---|---|---|---|---|
| Name or number | Type, source, preconditions | Artifact or state | Concrete check | pass, fail, or not assessed |

| Step | Error | Cause | Resolution | Retry result |
|---|---|---|---|---|
| Name or number | Observed evidence | Confirmed or suspected | Action taken or proposed | resolved, unresolved, or not retried |

## 7. Resource quality

- Every bundled script, reference, and asset has a clear consumer in the workflow.
- Scripts have minimal dependencies, helpful errors, and have been executed against representative inputs.
- File paths are portable and resolved relative to the skill directory when appropriate.
- Templates and examples do not contain stale placeholders.
- No referenced resource is missing or unreachable.

## 8. Verification and usability

- Completion maps to observable checks rather than subjective claims.
- The workflow defines proportional verification and reports anything unverified.
- Output format is explicit when consistency matters.
- Findings or decisions require evidence.
- The skill can handle incomplete inputs without inventing results.

## Verdict rules

- `fail`: at least one critical finding, or a high finding that prevents the core workflow.
- `pass with improvements`: no blocking defect, but at least one actionable finding remains.
- `pass`: no material findings; low-value stylistic preferences do not prevent a pass.
