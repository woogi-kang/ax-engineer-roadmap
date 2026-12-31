# Research

This directory records the external evidence behind the roadmap's role model, structure, and public cases. It keeps hands-on practice separate from cases reported by outside organizations.

## Documents

- [Public AX case catalog](public-ax-cases.md): compares workflows, human judgment, reported results, and evidence limits across 16 Korean and 24 international cases (40 total). The 25 baseline cases (`K01`–`K10`, `G01`–`G15`) use the detailed 7-part profile layout (`detailed`: problem, workflow, AI role, human judgment, controls or reported result, roadmap lesson, and evidence limits), whereas all 15 supplemental cases added on `2026-10-26` (`K11`–`K16`, `G16`–`G24`) use the structured 3-part summary layout (`summary`: `workflow`, `practice`, and `evidence`, plus claim records; claim-level dates, samples, and methods live in the [case registry](../../research/public-ax-cases.json)).
- [Public AX failure and stop cases](ax-failure-cases.md): read this before designing a capstone. Four Korean and 12 international cases that were stopped, reversed, sanctioned, or left unproven, with what was being changed, the deciding metric, why it stopped, and design checks. Even among the six `RECORD` (official-record) entries, only two (`FG02` tribunal ruling and `FG05` UK government evaluation report) directly cite primary public records; the other four (`FK01`, `FK02`, `FK04`, `FG11`) rely on secondary press reporting about those official dispositions, statutes, parliamentary submissions, or audits, as disclosed in each entry's limitations.
- [AX roles explained through job postings](hiring-signals.md): read this to understand the role. A curated sample of 39 posting bodies with responsibilities, requirements, recruitment signals, and check dates. Possible duplicates mean this is not a unique-vacancy count.
- [Monthly hiring snapshot](hiring-monthly/README.md): read this to see how many postings are out now. Every Korean AX, AI Agent, and FDE posting found each month at title level, with the collection criteria and procedure. The latest list, November 2026, has 156 JobKorea postings.
- [Supplemental hiring records](../../research/hiring-additions.json) reconcile the 441 rows in the 2026-12-14 CSV with the existing registries. The import reuses 294 monthly records and 34 records found only in the role review. Five of the 39 review records share JobKorea IDs with monthly postings. The `annotations` object links those IDs and stores career levels and follow-up observations for existing records.
  - Of the 85 additional postings, 27 displayed an application route when checked, 6 explicitly indicated closure and 52 had unknown application status. The `held` and `excluded` lists retain 27 pending records and one rejected record, respectively.
  - The site lists 413 searchable records. Reposts and possible duplicates across channels remain. Check dates are distinct from publication and application start dates. Preserve conflicting deadlines by channel and consult the original posting before applying.
- [Hiring competency labels](../../research/hiring-insights.json): the data behind the five findings at the top of the site's jobs page. It labels 206 domestic postings (178 supplemental records and 28 from the role review) with the kind of work, the entry condition for newcomers, and the required competencies.
  - The supplemental postings were reopened and read on 2026-12-28. The role-review postings use the records read on 2026-10-26 and 2026-10-27 (`read_at`). Each vacancy appears once. Postings whose text is an image, jobs based abroad, and jobs unrelated to AI are left out.
  - `required` lists competencies named in the requirements. `duties` marks only four things found in the job description: evaluation, monitoring, integration, and security. For the 29 postings whose duties could not be read, `work` and `duties` are `null`. `newcomer` is set only for the 43 postings that accept newcomers. `closed` means the posting had already closed when it was read.
  - AI did the labeling. Two separate passes over the kind of work agreed on 167 of 177 postings. The four duty marks come from a single pass, and no person has checked every label. Do not use this sample to estimate shares or trends in the hiring market.
- [2026-10-26 evidence refresh](evidence-refresh-2026-10-26.md): collection scope, additions, corrections, access failures, and held material.
- [Public case-to-practice table](public-case-application-map.md): shows where the original 25 cases inform practice and suggests questions from 15 additions.
- [Public AX Engineer role review](ax-engineer-role-review.md): separates the 2026-07-23 baseline from role and training evidence checked on 2026-10-26, and compares internal AX with adjacent responsibilities.
- [Developer and AI Agent roadmap review](roadmap-benchmark-review.md): explains what this project borrows from existing roadmaps and what it adds for AX work.
- [Evidence review for operations and adoption](operating-evidence-review.md): publication and observation dates, samples, and limitations of organizational surveys informing costs, policy compliance, and role-specific acceptance.
- [Source policy](source-policy.md): defines how the repository separates facts, public research, practitioner evidence, and hypotheses.
- [Standards and proposals to review](standards-watchlist.md): separates plans from actual product support and records checks before inclusion in the core curriculum.

## How to read this directory

- `case-studies/` contains cases designed for direct execution or practice in this repository.
- Public cases in this directory are structured references based on official announcements and customer stories from outside organizations.
- A metric reported by a company or vendor is not treated as independently verified when its method and underlying data are unavailable.
- Reusing an idea from a public case still requires new decisions about data, approval, authority, evaluation, stopping, and recovery in the target organization.

## Scope of this evidence update

All 25 existing public cases were attempted on 2026-10-26. Main source bodies were read for 24; K06 POSCO remains historical because access failed. Fifteen workflow cases bring the catalog to 40. The [case registry](../../research/public-ax-cases.json) contains 54 unique URLs, including all 26 original sources.

The 39 job records show 19 open signals, 12 closed signals, and eight unknown states. Only GM has a verified publication date after 2026-08-01; the other 38 records are undated. Check dates do not substitute for publication dates, and this sample does not establish market growth or decline.

Company figures without observation periods, samples, or methods remain self-reported. Follow-up external evidence does not change the evidence levels of the one runnable public simulation and 14 designs without execution evidence.
