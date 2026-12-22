# Project working instructions

## Scope and existing changes

Work within the current user request. Preserve uncommitted changes and research evidence, and read current files before editing them. Permission to implement or edit documents does not authorize commits, pushes, or deployment. Build a new website only when separately requested.

## Korean writing

Use the `korean-humanizer` skill whenever adding Korean content or revising Korean sentences. The skill is [hjongc/humanizer-kr](https://github.com/hjongc/humanizer-kr). Read the session's registered `SKILL.md` and obtain the full instructions. If it is not registered, read the repository's `SKILL.md` and `references/` and apply them. If the skill cannot be located or read, report that limitation and do not claim the pass is complete.

1. Verify sources and scope, then draft the content. Establish facts, numbers, dates, and implementation status at this stage.
2. Review added or changed Korean text for translationese, inflated claims, abstract wording, and repetitive sentence patterns.
3. Edit only the identified passages. Preserve the plain tone of technical documentation and do not rewrite sound existing prose merely for uniformity.
4. Compare proper names, numbers, dates, quotations, technical abbreviations, and evidence links before and after polishing. Revert edits that alter meaning or claim boundaries.
5. Check that the English edition describes the same responsibilities, procedures, exit criteria, and limitations.

Apply the skill's change-rate limits between the completed substantive draft and its polished version. Do not combine evidence additions with stylistic edits when measuring that rate, or discard needed evidence because an addition is long. Bulk updates to other installed skills or system settings are outside the writing task.

## Evidence and validation

Distinguish publication date, observation period, and verification date. Do not present inaccessible sources, self-reported outcomes, or historical job listings as currently verified facts. Adding practice instructions is different from implementing runnable code; do not raise a case's implementation stage or outcome grade without evidence.

Run the documentation, case, and practice checks relevant to the change once, then the full check (`npm run validate`) once at the end. Do not repeat passing checks without a reason or run benchmarks nobody asked for. Check more when a change reaches widely, such as shared tools or deployment settings. Automation does not establish bilingual semantic parity or factual accuracy, so review the prose separately. Report observed results and remaining limitations. List problems found outside the request instead of fixing them.

Confirm findings from other agents or review bots against the code and sources before acting on them. If a finding is wrong, state why and move on.

## Course materials (`training/`)

Read [training/CLAUDE.md](../training/CLAUDE.md) before changing files under `training/`. It holds the folder, course-content, and tone rules, and some tools do not load a nested `CLAUDE.md` automatically.

## Branching and staging workflow

Do not merge web (`training/site/`) or service changes directly into `main` without staging verification.

1. Work on a feature branch (`feat/*`, `fix/*`, etc.) and open a PR into `dev` first.
2. After merging into `dev`, verify the live UI and behavior on `dev.axroadmap.com`. Non-production domains must keep `X-Robots-Tag: noindex, nofollow` via `training/site/functions/_middleware.js`.
3. Only after staging verification passes, open a `dev` → `main` PR to release to production (`axroadmap.com`). Commit, push, and merge only with user approval.

### Verification commands

- Docs, links, research registries, case boundaries, README rendering, and VOC Python tests: `npm run validate`
- 10-stage AX Desk Python labs (105 tests): `cd labs && pytest`
- Korean AX skills & capstone workbench tests (33 tests): `pytest skills/tests capstone/tests`
- Browser practice engine smoke test (Node.js 26): `node --test training/site/engines/smoke.test.mjs`
- Learning site TypeScript check: `cd training/site && npm run typecheck`
