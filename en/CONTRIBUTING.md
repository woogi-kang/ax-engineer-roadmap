# Contributing

AX Engineer Roadmap prioritizes contributions that strengthen decisions and evidence that can be validated in practice, rather than contributions that merely add more technology names.

## What you can contribute

- Missing competencies, lifecycle stages, or failure modes
- Outdated or incorrect sources
- Constraints and counterexamples from specific industries
- Deployment cases that do not identify an organization or person
- Template improvements
- Typo, broken-link, and accessibility fixes
- News, tips, and hands-on reviews for the blog

## Small fixes can be sent right away

Small fixes such as typos, broken links, and awkward sentences need no setup.

- Edit the file on GitHub and open a pull request. You do not need Node.js or Python; CI runs the checks.
- You may fix only the Korean or only the English edition. A maintainer aligns the other edition before merging.
- If you could not apply `korean-humanizer`, say so in the pull request. A maintainer checks the sentences before merging.
- To only report what needs fixing, open an [issue](https://github.com/woogi-kang/ax-engineer-roadmap/issues/new/choose).

New cases and competency entries, source or figure changes, and script changes follow the steps below.

## Before contributing

1. Read the [source policy](research/source-policy.md).
2. Search existing issues and pull requests.
3. If the change substantially alters the content, agree on the scope in an issue first.
4. Confirm that it contains no confidential information about a company, customer, or colleague.

## Local setup and full validation

Validate locally unless the change is a small fix. Use Node.js `22.23.4` or newer and Python `3.11.18` or newer. Run the same validation as CI from a fresh clone.

```bash
npm run verify
```

`verify` installs the dependency used for README rendering checks, then checks internal links, bilingual mirrors, case metadata, the public-case, failure-case, and hiring registries, version synchronization, README rendering, source-record validation regression tests, the Beauty/D2C Python tests and committed-artifact reproduction, and npm security audit. Full external-link health depends on the network and therefore runs separately through `npm run check:external` and the weekly workflow.

## Website, practice engines, and Python suites

- Run `cd labs && pytest` to verify the 10-stage AX Desk Python labs, and run `pytest skills/tests capstone/tests` from the repository root to verify the Korean AX skills pack and DocOps capstone service.
- From the repository root, run `node --test training/site/engines/smoke.test.mjs` with Node.js 26. These engine tests require no packages or course data.
- For site changes, follow the [site guide](../training/site/README.md) to run the type check and static build. Run `python3 training/site/scripts/test_ax_projects.py` from the repository root to verify the AX examples.
- For course index or navigation changes, run `python3 tools/build_readme.py --check` from `training/`. Preserve existing student URLs.
- Include the chapter URL, exercise title, browser, reproduction steps and expected and actual output in a bug report. Leave names and real customer data out of examples.

## Blog posts

News, tips, and hands-on reviews that do not belong to a lesson go on the [blog](https://axroadmap.com/blog/).

- Agree on the topic of a new post in a [blog post proposal](https://github.com/woogi-kang/ax-engineer-roadmap/issues/new?template=blog-proposal.yml) first. Send typo and broken-link fixes without a proposal.
- One post is one `training/blog/<english-name>/README.md`. Open the pull request against `dev`. Follow the [blog writing guide](../training/blog/README.md) (Korean) for the format and acceptance criteria.
- News links the official announcement and records the verification date. A review states the version, period, and scope the author actually used. Disclose interests and anything received in the post.
- The blog is published in Korean only. An English edition is not required.

## Roadmap item format

New roadmap items should answer the following questions whenever possible.

```markdown
## Item name

### Why it matters
### What to know
### How to decide
### What to practice
### What evidence to produce
### Failure modes
### Who must agree
### Sources
```

When adding a tool or course, do not list only its name. Explain which competency it helps practice and how.

When adding a Korean roadmap document, update the same path under `en/`. The English edition must preserve the same decisions, practice, and evidence rather than serving as a summary.

## Writing and terminology

Apply the `korean-humanizer` skill whenever adding Korean content or revising Korean sentences. The skill is [hjongc/humanizer-kr](https://github.com/hjongc/humanizer-kr). If it is not installed, read the repository's `SKILL.md` and follow its minimal-edit procedure. Verify the evidence and write a draft first, then identify and polish awkward passages in the changed text and reread it for preserved meaning. Follow the [project working instructions](AGENTS.md).

- Do not change facts, numbers, dates, proper names, quotations, technical abbreviations, or evidence links for stylistic reasons.
- Keep technical documentation plain and do not replace sound existing prose in bulk.
- Compare responsibilities and validation criteria with the English edition. Automation alone does not establish semantic parity.
- Write primarily for AX Engineers, presenting other roles through their collaboration responsibilities.
- Name the role or owner responsible for approval, review, and operations rather than writing only 'human'.
- Reduce translationese and abstract wording by describing concrete workflow actions. Retain established terms such as data contracts and API contracts.
- Do not translate code identifiers, state values, file paths, or commands.
- Explain new terms at first use and update the related Korean and English documents together.

## Case-study format

A case should include at least:

- problem and users;
- current workflow;
- constraints and non-goals;
- hypotheses and choices;
- implementation and deployment scope;
- evaluation and failure handling;
- adoption and handoff;
- outcomes and limitations;
- reusable patterns.

Add `case.json` to each new case directory and follow [`case.schema.json`](../case-studies/_schema/case.schema.json). Keep documentation readiness in `status` separate from the level of verified evidence in `evidence_stage`.

Do not mix current execution with the target design. Put only the scope demonstrated by published artifacts in `current_write_impact`, `current_autonomy`, and `implemented_project_stages`. `implemented_project_stages` identifies stages with implemented functionality, not completion of all exit criteria such as the minimum evaluation count and independent review. Put broader designed targets in `designed_write_impact`, `designed_autonomy`, and `designed_project_stages`. After changing `case.json`, run `npm run generate:cases` and commit the regenerated current-scope and design-target tables in the Korean and English case documents.

Add or change a public organization case in [`public-ax-cases.json`](../research/public-ax-cases.json). Write the case text in the case's `catalog`. Where a sentence is already recorded in `claims`, refer to the claim by ID instead of writing it again. Regenerate the overview table and case sections in both language catalogs with `npm run generate:public-cases`. Do not edit those blocks by hand. Update the case and source-URL counts at the top of the document in the documents themselves. Keep source provenance, deployment stage, and outcome verification in separate fields.

Add failure and stop cases separately from the success catalog, to [`ax-failure-cases.json`](../research/ax-failure-cases.json). Regenerate the summary table and case records in both language documents with `npm run generate:failure-cases`. Do not edit those blocks by hand. Update the counts at the top of the document and the cause table in the documents themselves. After changing `related_case_studies`, run `npm run generate:failure-links` to regenerate each case's `Failure-case check` and the link table in the case index.

Add posting records to [`hiring-signals.json`](../research/hiring-signals.json). Regenerate the record index and record sections in both language explainers with `npm run generate:hiring-signals`. Do not edit those blocks by hand. Update the summary sentences at the top of the document in the documents themselves. For the monthly list, build the JSON by following the [collection criteria](research/hiring-monthly/README.md), then run `npm run generate:hiring-monthly` to update the list and the README summary.

To claim an outcome measured by the contributor, provide its period, sample, and calculation method. If those details cannot be disclosed, remove the figure and retain only observable states. When citing an outside organization's reported metric, identify the reporting party and unreported conditions, and distinguish self-report from independent verification. Follow the [source policy](research/source-policy.md).

## Pull requests

- Keep one issue or argument per pull request.
- Explain why the change is needed and how it affects readers.
- Record the verification date and source type for new links.
- Run `npm run verify` unless the change is a small fix.
- Even when a draft is generated with AI, the submitter must personally review its facts and language.
- Apply `korean-humanizer` to added or revised Korean passages and verify that their meaning is preserved. If you could not apply it, say so in the pull request.

## License

All contributions to this repository—including the roadmap, platform code, labs, skills, capstone, lesson materials, quizzes, and exercise data—are distributed under the [MIT License](../LICENSE). See [NOTICE.md](../NOTICE.md) for third-party attributions. Do not reproduce another person's documents, tables, or images verbatim.
