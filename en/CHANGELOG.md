# Changelog

This project follows the intent of [Semantic Versioning](https://semver.org/) to record changes to the structure and compatibility of its public content.

## [Unreleased]

### Added

- Added "Five findings from the postings" to the top of the jobs page. The counts come from labels attached after reading 206 domestic postings (`research/hiring-insights.json`), and each tab shows bars, lessons to prepare with, and folded source postings
- Added 8 lessons in two new subjects on local LLMs: Getting Started with Local LLMs (when to use them, finding models, sizing for your computer, runtimes) and Choosing Local Models (multimodal models, decision models, comparing models, on-device AI). The regular course grows from 177 to 185 lessons, with 94 more review questions and 64 more practice cells
- Added the mini project "An inbox that works offline" (`offline-inbox`), bringing the total from 13 to 14
- Added the December 2026 monthly hiring snapshot: 181 Korean AX, AI Agent, and FDE postings that opened 2026-11-28 to 2026-12-27 (AX 73, AI Agent 66, FDE 42), with 109 excluded. Includes 23 reposts with the same company and title as November
- Added an introduction page for each of the 22 foundation courses (one URL per course, such as `/lectures/python/`) and a "What is an AX Engineer?" page (`/ax-engineer/`) on the learning site. The advanced index now explains agent harnesses. Old `/lectures/#stage-2` links open the new course pages
- Added a blog (`/blog/`) and a blog RSS feed to the learning site. Posts live in `training/blog/`, with a proposal issue form and a writing guide

### Changed

- Removed the month-over-month change in posting counts from the jobs page and relabeled the platforms' tags from "required skills" to "posting tags"
- Moved the Ollama setup guide from lesson 1 of LLM APIs and Prompting to lesson 1 of Getting Started with Local LLMs

## [0.7.0] - 2026-12-23

### Added

- Grew the regular course from 114 to 177 lessons: 36 lessons in six new subjects (LLM APIs and prompting, RAG, tool calling and MCP, LangChain and LangGraph, AI agents and harnesses, LLM operations), 4 on CSS, 9 on FastAPI (from a first server to PostgreSQL storage and a React or Next.js front end), and single lessons on Python command-line tools, pytest, sign-in and sessions, retries and idempotency, classification metrics, and Git conflicts
- Added 13 mini projects that learners build on their own, with completion criteria for each step and a sample solution. Starter files download as one zip
- Added 6 extra lessons (setting up a development environment, designing a service logo with AI, and four on how the web and React work). The 8 tools and collaboration extras became lessons 121–128, and their old addresses redirect to the new ones
- Reorganized the AX course into six parts and added lessons on vector RAG, graph RAG, tool calling, agent frameworks, and multi-agent systems
- Raised the number of review questions to 2,852, each with an explanation for every choice. The course now has 2,613 practice cells and 216 step-by-step scenes and experiments
- Added the records and verdicts from reading and running every lesson (`training/audit/`)

### Changed

- Lessons are now numbered within each subject, while folders and addresses stay the same. Lesson 3 of "Terminal and Git" was split in two, and resolving conflicts continues in a new lesson
- Redesigned the learning site and updated the job postings to 2026-12-18
- Corrected the guidance on secrets, permissions, and data loss, and the order of the exercises. Firebase console menu names now follow the official documentation. Subjects that continue from an earlier lesson include starter files
- Reran the Docker, PostgreSQL, pgvector, Neo4j, and Ollama exercises on real containers and models and matched the printed output
- Aligned the starter code, instructions, and tests of the 10-stage labs with the lessons, now 116 tests, and added runnable examples and diagrams to all 7 technical foundations guides

### Fixed

- Moved the Lab 04 Anthropic provider default from `claude-sonnet-4-5`, retired on 2026-11-30, to `claude-sonnet-5-6`, and adapted the request parameters and the handling of replies with no tool call or cut-off output to the new model (a live API run on 2026-12-22 passed the `golden` and `holdout` release gates)
- The Lab 04 eval report now lists fallback reasons with counts, so connection errors are not mistaken for poor model quality, and the `labs/` READMEs explain how to fix the macOS certificate error
- Failed commercial API calls now keep the error message sent by the server, and `ANTHROPIC_BASE_URL` no longer causes a 404 when set without `/v1`
- When two requests with the same `action_key` reach Lab 08 `submit_action()` at once, the late one now gets the result saved first instead of a SQLite error
- A capstone report can now be approved or rejected only once, from `DRAFT`. Deciding it again returns HTTP `400`, and only one of two simultaneous decisions is saved
- The capstone container no longer fails to start, or stays unreachable from the host, when `.env.example` is copied as the README describes
- The café allergy example (lesson 152) no longer swaps in an ingredient the customer did not mention, and the RAG lessons now stop an answer that repeats itself without end

## [0.6.0] - 2026-12-17

### Added

- Added installable Python package `ax-kr-skills` (`skills/pyproject.toml` for `hwpx-kit` and `kr-public-api`), containerized `ax-docops-workbench` (`capstone/Dockerfile`, `.env.example`, demo RBAC, hybrid BM25+TF-IDF retrieval, 4-clause policy review), and the `skills-and-capstone` CI job (33 tests)
- Packaged `@axroadmap/browser-practice-engines` (`training/site/engines/package.json`, `index.mjs`, `README.md`, 9 smoke tests) as a standalone browser practice runtime
- Added Firebase chapters 117–120 and 8 tools & collaboration extra lessons (114 chapters + 10 extras = 124 MIT-licensed courses and PDFs)
- Added `research/hiring-additions.schema.json` validation and `.gitattributes` `linguist-generated` rules so GitHub language stats reflect Python/TypeScript/JavaScript source code

### Changed

- Converted the entire repository—including all 124 course decks, PDFs, quizzes, practice modules, website, labs, skills, and capstone—to pure MIT Open Source and removed AI crawler blocks from `robots.txt`
- Deepened all 7 `technical-foundations/` guides (KO/EN), 4 `toolkit/` templates, 10 Tier-2 case studies (KO/EN), `research/standards-watchlist.md` (updated 2026-12-17), and public cases `G16–G24` with Mermaid architecture diagrams, schemas, quantitative calculations, and current standards (MCP `2026-07-28`/`SEP-2577`, OWASP Agentic Top 10, OTel GenAI)
- Hardened all 10 AX Desk Python labs (`labs/`, 105 tests) with real Anthropic/Gemini/Ollama HTTP adapters, single-transaction state guards, MCP `CallToolResult`, crash recovery, URL egress validation, and standard OTLP/JSON export
- Updated `training/site/` dependencies (`next` 16.5.1, `lucide-react` 1.91.0, `shiki` 4.6.1, `@codemirror/view` 6.44.3, `@fontsource-variable/jetbrains-mono` 5.3.1) and pinned GitHub Actions SHAs

### Fixed

- Fixed path injection, stored XSS, and role-enforcement gaps in `capstone/`, plus OWPML structure, ZIP-bomb guards, service-key encoding, and statutory summary accuracy in `skills/`
- Fixed stale/incomplete record filtering and safety-flag preservation in `case-studies/beauty-d2c-voc/`
- Resolved all 18 open repository-wide CodeQL alerts (ReDoS in `sql-core.mjs`, `compare.mjs`, and `gen.py`; HTML/Mermaid parsing in `chapter.ts` and `topic.ts`; path-injection and shell execution in lecture demo tools)
- Expanded `training/site/public/_routes.json` so non-production staging (`dev.axroadmap.com`) emits `X-Robots-Tag: noindex, nofollow` across all page routes while bypassing static assets

## [0.5.0] - 2026-12-16

### Added

- Added the 10-stage zero-dependency Python code lab suite (`labs/`, AX Desk `v0.1` → `v1.0`, 80 pytest tests) and the `Validate AX Desk labs` GitHub Actions workflow
- Integrated the browser-native Next.js + Pyodide/PGlite interactive learning platform (`training/site/`, live at `axroadmap.com`) with a 2-tier curriculum for both non-developer practitioners and junior/senior developers
- Switched root `README.md` and `labs/README.md` to English-first (preserving `README.ko.md` and `labs/README.ko.md`), declared MIT licensing for `labs/` in `labs/pyproject.toml` and `NOTICE.md`, and added English verification commands to `AGENTS.md`

- Added 12 AX, AI agent, and FDE posting records (J028–J039), bringing the hiring registry to 39, and recorded per-platform access results and held candidates from 2026-10-27
- Added a monthly title-level list of every Korean AX, AI Agent, and FDE posting (October 2026: 138 JobKorea postings), with collection criteria, procedure, and a generator and check script
- Added a last-month job-posting summary (postings and open counts by type) with monthly list links to Step 1 of both root READMEs, regenerated and checked with the monthly list
- Added 16 public AX failure and stop cases (4 Korean, 12 international) with the attempted change, deciding metric, outcome, cause tags, sources and check dates, a capstone design checklist, structured data and a bilingual consistency check
- Added linked failure-case checks (`Failure-case check`) to all 15 case documents and a per-case link table to the case index, generated and checked from `ax-failure-cases.json` (`npm run generate:failure-links`)

- Added the November 2026 monthly hiring snapshot (applications opened 2026-10-28 to 11-27, 156 JobKorea postings, 139 new versus October) and exclusion reason codes for sales, overseas jobs, business development and planning, trainee recruitment, instructors, control hardware, university faculty and researchers, advertising creative, and HR or general affairs

### Changed

- Generated the record index and record sections of the job-posting explainer, and the summary table and case records of the failure and stop cases, from their JSON registries (`npm run generate:hiring-signals`, `npm run generate:failure-cases`); the checks now fail when a document differs from the generated output or the cause table counts differ from the registry. Document content is unchanged
- Restructured the root README as a step-by-step roadmap for juniors and career changers (starting-point table, Steps 1–5 with documents and self-checks, FAQ)
- Linked the capstone design checklist from the common project tools, toolkit index, workflow execution rules, experiment card, Week 1 of the 12-week path, and the public case-to-practice table, and added failure-case, posting-record, and monthly-list update steps to the contribution guide
- Generated the overview table and case sections of the public AX case catalog from `public-ax-cases.json` (`npm run generate:public-cases`), moving the case text that existed only in Markdown into each case's `catalog` field. Sentences already recorded in `claims` are taken from the claim when rendering instead of copied, and the check fails when a document differs from the generated output. Document content is unchanged apart from one duplicate blank line removed before G16
- Added a short path for small fixes to the contribution guide (edit on GitHub without setup, fix one language only, maintainers check the Korean polish) and named the skill repository that `korean-humanizer` refers to in the contribution guide and working instructions
- Added the caution on inferring from case names and evidence stages, previously only in Korean, to the English case index
- Added a section to both root READMEs stating the repository's goal and, for each of three pillars (market observation, competency map, practice kit), what is available now and what does not exist yet
- Renamed the two job-posting pages to "AX roles explained through job postings" (curated sample for understanding the role) and "Monthly hiring snapshot" (full monthly list), and opened each with its purpose and a link to the other

### Fixed

- Updated the monthly-list generator, check, and collection criteria so a posting whose page was removed after listing (M2610-131, 404 confirmed on 2026-11-27) keeps its entry and status while only its link is dropped

## [0.4.0] - 2026-10-27

### Added

- Added 15 company/institution workflow cases, bringing the catalog to 16 Korean and 24 international entries, with recheck results, corrections, and access failures for the original 25
- Added 27 bilingual job-posting records with responsibilities, requirements, recruitment signals, publication/check dates, structured data, and status/date validation
- Added the 2026-10-26 evidence refresh record covering collection scope, held material, source access, and limitations
- Entry routes for early-career, software-experienced, and domain-experienced learners with initial deliverables and review gates
- A P3 UI integration checklist and P5 reusable skill card, with failure tests and adopt, hold, and retire criteria
- A standards review list separating proposals, specifications, and product support, with criteria for core-curriculum inclusion
- Role comparisons reviewed on 2026-10-26 and follow-up evidence for public cases K04, K05, and G08
- Claim-level publication, observation, and verification dates, sample, method, access status, limitations, and validation for public cases
- Project and contribution instructions requiring `korean-humanizer` for added or revised Korean content
- A public AX catalog covering 10 Korean and 15 international cases, plus an application map for all 25
- Simulation cases for public petitions, credit and underwriting, equipment anomalies, care records, and regulated evidence documents
- An `industry` metadata axis for cross-industry, retail, public sector, finance, manufacturing, healthcare and social care, and legal and life-science contexts
- A JSON registry for all 25 public cases with source provenance, deployment stage, outcome verification, source URLs, and internal-case links
- `SECURITY.md`, `SUPPORT.md`, `CITATION.cff`, CODEOWNERS, a bug form, Dependabot, and CodeQL
- A case-industry filter with URL state and case metadata for industry, difficulty, risk, and evidence stage
- Weekly external-link health checks and one-command fresh-clone validation (`npm run verify`)

### Changed

- Aligned P1 input boundaries, P4 simulation and P5 entry criteria, and the order of failure tests before production deployment in the final review
- Distinguished partial VOC functionality from full P1 completion and stated the actual scope of its traceability metric
- Corrected IBM's NPS/CSAT conflation, people-versus-usage units in a care case, and planned/pilot/operating classifications, recording follow-up or corrected claims for nine cases
- Restored missing bilingual case controls and review conditions, consolidated repeated guidance, and aligned rules for directly measured and externally reported outcomes
- Updated the MCP baseline to the 2026-07-28 specification with legacy compatibility and long-running task resumption, cancellation, and outcome reconciliation
- Strengthened authority revocation, policy-outage handling, version-change evaluation, repeated trials, and role-specific acceptance in both language editions
- Added total cost per completed workflow, review and rework burden, and scale and stop conditions to experiment and candidate templates
- Retained one published implementation and 14 design documents, distinguishing partial source updates from full reverification
- Expanded applied cases from 10 to 15 and synchronized the README, English edition, and interactive roadmap
- Connected the 10 existing practices to relevant public-case design questions and control patterns
- Aligned the Korean README and interactive roadmap around one AX definition, case-title set, and editorial voice
- Added a copy-sync check for the shared definition and 15 case titles
- Linked each Korean case's evidence stage to a standard evidence section and added validation for those links
- Added a GFM rendering check for unresolved emphasis, links, and images in the root README
- Generated site case data from the `case.json` files and added a drift check
- Separated current execution from the designed target for write impact, autonomy, and P1–P5 stages
- Separated generated outputs from presentation assets in the Beauty/D2C manifest and added clean-run byte verification
- Gated Pages deployment on documentation, case, Python, and site validation
- Patched the Next.js, React, Vite, Cloudflare, and Wrangler dependency set and reduced the npm audit result to zero

### Removed

- Removed the existing web project, site links, and deployment configuration while retaining independent documentation, case, and practice validation

### Security

- Pinned GitHub Actions to full commit SHAs and added pull-request dependency review
- Documented private vulnerability reporting and a good-faith security research policy

## [0.3.0] - 2026-07-31

### Added

- A case catalog with a machine-validated `case.json` metadata contract
- Cases for files and CSV to AX Hub, identifying follow-up actions for approval from Slack meeting records, shared mail assistance across workflows, and a shared agent operations foundation
- Cases for employee access, tax-invoice/payment reconciliation, card expenses, vendor/account changes, and inventory exceptions
- Case metadata distinguishing domains, difficulty, competencies, and prerequisite cases
- An applied AX case group in the interactive roadmap
- A synthetic Beauty/D2C VOC data contract, normalization and classification pipeline, regression evaluation, runbook, and result dashboard

### Changed

- Unified the primary repository and site name as `AX Engineer Roadmap`
- Reworked the README case overview around available workflows, starting conditions, and execution scope
- Expanded applied cases from five to ten and synchronized the site and both language editions
- Clarified the scope as a universal AX core with Korean organizational conditions
- Made AX Engineers the primary readers and reframed the other groups as collaborators
- Replaced internal shorthand in the Korean edition with terms used in day-to-day work
- Aligned the Korean and English entry paths, eight-stage structure, projects, and interactive site
- Renamed the Korean lifecycle to the eight-stage AX workflow transformation and aligned stage names and order
- Configured the interactive roadmap as a static GitHub Pages export and preserved Korean word boundaries on mobile
- Reduced the mobile hero, kept a GitHub link visible, added a primary start action, and made roadmap groups collapsible
- Synchronized role, readiness, and search filters with the URL for sharing
- Reordered the README around the role definition, quick start, applied cases, roadmap structure, and hiring signals
- Reclassified electronic tax invoice reconciliation under finance and procurement
- Removed four unused banner candidates and their generation prompts

## [0.2.0] - 2026-07-26

### Added

- Starting-point diagnosis by role and organization readiness
- AX Engineer execution guidance and collaboration guides for business practitioners, leaders, and data, security, and operations owners
- Technical foundations for software and APIs, LLMs, agents, tools and MCP, evaluation, operations, and security
- Five practice projects from safe assistance through reuse in a second workflow
- Review of roadmap.sh and the AI Agents roadmap, its AX gaps, and Korean adoption conditions
- Korean and English interactive roadmap

### Changed

- Expanded the developer-oriented entry path into a multi-role structure
- Required real reuse in a second workflow before defining a shared harness
- Reframed contribution nodes around decisions, practice, and evidence

## [0.1.0] - 2026-07-23

### Added

- Role model and responsibility boundaries for internal AX Engineers
- Competency framework across eight areas
- Four proficiency levels based on deployment responsibility
- Eight-stage workflow transformation lifecycle
- Five-level organizational AX maturity model
- Twelve-week practice path with organization and public-simulation tracks
- De-identified Beauty/D2C VOC case
- Templates for workflow discovery, prioritization, execution, experiments, and evidence
- Role review and source policy based on public job and practitioner materials
- Public contribution rules and GitHub issue and pull-request templates
- Complete English edition of the roadmap, lifecycle, maturity model, practice path, case, and toolkit

[Unreleased]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.7.0...HEAD
[0.7.0]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/woogi-kang/ax-engineer-roadmap/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/woogi-kang/ax-engineer-roadmap/releases/tag/v0.1.0
