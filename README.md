<p align="center">
  <img src="assets/banners/readme/operating-console.png" alt="AX Engineer Roadmap: context, action, evidence" width="100%">
</p>

# AX Engineer Roadmap

[![Validate](https://github.com/woogi-kang/ax-engineer-roadmap/actions/workflows/validate.yml/badge.svg)](https://github.com/woogi-kang/ax-engineer-roadmap/actions/workflows/validate.yml)
[![Labs](https://github.com/woogi-kang/ax-engineer-roadmap/actions/workflows/labs.yml/badge.svg)](https://github.com/woogi-kang/ax-engineer-roadmap/actions/workflows/labs.yml)
[![CodeQL](https://github.com/woogi-kang/ax-engineer-roadmap/actions/workflows/codeql.yml/badge.svg)](https://github.com/woogi-kang/ax-engineer-roadmap/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Live Site](https://img.shields.io/badge/Live%20Site-axroadmap.com-111827.svg)](https://axroadmap.com/)

[English](README.md) · [한국어](README.ko.md) · [Interactive Site (KO)](https://axroadmap.com/) · [Python Labs (`labs/`)](labs/README.md) · [Korean AX Skills (`skills/`)](en/skills/README.md) · [DocOps Capstone (`capstone/`)](en/capstone/README.md) · [Build the site](#build-the-learning-site) · [Contribute](en/CONTRIBUTING.md)

An **AX Engineer** identifies work AI can help with, integrates it into existing systems, and evaluates the results. The engineer and the process owner decide which steps to automate and where people need to make decisions. AX stands for AI Transformation. Titles and responsibilities vary by organization.

This open-source repository serves **two audiences working together on AI Transformation**:
- **Junior & Senior Developers** moving into AX Engineering — with a 5-step engineering roadmap, **10 runnable Python code labs (`labs/`, 116 tests, zero external runtime dependencies)**, **Korean AX skills & DocOps capstone (`skills/`, `capstone/`, 39 tests)**, and P1–P5 verification criteria.
- **Business Practitioners & Non-Developers** driving AX inside their organizations — with a zero-install browser learning platform ([axroadmap.com](https://axroadmap.com/) powered by Pyodide & PGlite), workflow redesign templates, approval/governance frameworks, and 56 documented public & failure cases.

## Choose Your Track

| Who you are | Where to start | What you get |
| --- | --- | --- |
| **Junior / Senior Developer** (building AX systems) | [AX Desk Python Labs (v0.1 → v1.0)](labs/README.md) · [AX Engineer path](en/tracks/ax-builder.md) | 10 runnable labs (116 tests): Discovery, State Machine, Idempotent Pipeline, LLM Eval Gate, Local LLM Sizing, Hybrid RAG + ACL, MCP Server + Tool Guard, Durable HITL, AI Gateway Security, OTel LLMOps |
| **Non-Developer / Business Practitioner** (driving AX at work) | [Business practitioner guide](en/tracks/business-practitioner.md) · [Working templates](#working-templates) · [Interactive site (KO)](https://axroadmap.com/) | Zero-setup browser exercises, workflow discovery & execution-contract worksheets, approval boundary checklists, non-developer glossary |
| **Want to run code in the browser without setup?** | [Python basics (KO)](https://axroadmap.com/chapters/12-python-basics/#practice) | In-browser Pyodide & PGlite practice engine with instant output checks |
| **Want to reuse the engine, labs, or lessons?** | [Standalone smoke test](#build-the-learning-site) · [MIT License](LICENSE) · [Third-party notices](NOTICE.md) | MIT-licensed practice engine (`training/site/engines/`), lab suite (`labs/`), skills (`skills/`), capstone (`capstone/`), and full course materials (`training/`) |

## 60-Second Quickstart (No API Keys Required)

Run all 10 Python engineering labs (116 tests), the Korean AX skills and DocOps capstone suite (39 tests), the synthetic VOC classification pipeline, or the standalone browser-engine test suite right from the repository root:

```bash
# 1) Run all 10 AX Desk Python labs (Python 3.11+ stdlib + pytest only)
cd labs && pytest && cd ..

# 2) Run the Korean AX skills pack (HWPX + Public API) and DocOps capstone tests
pytest skills/tests capstone/tests

# 3) Reproduce the synthetic customer-feedback (VOC) pipeline (16 messages, stdlib only)
python3 case-studies/beauty-d2c-voc/pipeline/run_pipeline.py --verify-committed

# 4) Run the standalone practice-engine test suite (Node.js 22+, 9 tests)
node --test training/site/engines/smoke.test.mjs
```

### Open-Source Software Modules (All MIT)

| Module | Location | What it provides | Verification |
| --- | --- | --- | --- |
| **`@axroadmap/browser-practice-engines`** | [training/site/engines/](training/site/engines/README.md) | Reusable Web Worker + Node.js runners for Python (Pyodide), PostgreSQL (PGlite with Korean-aligned `psql` output), and async JS cells | `node --test training/site/engines/smoke.test.mjs` |
| **`ax-desk-labs`** | [labs/](labs/README.md) | 10 zero-dependency Python AX engineering labs (`v0.1`→`v1.0`: Eval Gate, Hybrid RAG + ACL, MCP Tool Guard, Durable HITL, AI Gateway, OTLP LLMOps) | `cd labs && pytest` |
| **`ax-kr-skills`** | [skills/](en/skills/README.md) | Reusable OWPML/HWPX parser & generator (`hwpx-kit`) + Korean public Open API connectors (`kr-public-api`: G2B, NTS, Law, Bizinfo) | `pytest skills/tests` |
| **`ax-docops-workbench`** | [capstone/](en/capstone/README.md) | FastAPI reference AX DocOps service with BM25/TF-IDF pre-retrieval ACL, multi-clause policy review, HITL HWPX reports, and `Dockerfile` | `pytest capstone/tests` |

### Classify customer feedback

A customer reports that the pump on a product will not work. Is a packaging label enough to route the case automatically? After running command #3 above, look for `voc-006` in the [review queue](case-studies/beauty-d2c-voc/artifacts/review-queue.json). The rules identify a packaging issue, but the missing product ID sends it to a person. The [runbook](en/case-studies/beauty-d2c-voc/RUNBOOK.md) explains how to change the inputs.

## Contents

- [What this repository is building](#what-this-repository-is-building)
- [What does an AX Engineer do?](#what-does-an-ax-engineer-do)
- [Find your starting point](#find-your-starting-point)
- [Roadmap at a glance](#roadmap-at-a-glance)
  - [Step 1. Understand the role](#step-1-understand-the-role)
  - [Step 2. Learn the technical foundations](#step-2-learn-the-technical-foundations)
  - [Step 3. Learn the sequence for changing a workflow](#step-3-learn-the-sequence-for-changing-a-workflow)
  - [Step 4. Build artifacts through projects](#step-4-build-artifacts-through-projects)
  - [Step 5. Broaden your range with cases](#step-5-broaden-your-range-with-cases)
- [Build the learning site](#build-the-learning-site)
- [Working templates](#working-templates)
- [Frequently asked questions](#frequently-asked-questions)
- [Source principles and participation](#source-principles-and-participation)

## What this repository is building

This repository helps developers preparing for AX engineering and practitioners leading AX at work **check what the market actually asks for with data, build work that matches it, and show that work with evidence**. It is building three things. The table also lists what does not exist yet.

| Pillar | Available now | Not yet available |
|---|---|---|
| Market observation | [AX roles explained through job postings](en/research/hiring-signals.md) · [Monthly hiring snapshot](en/research/hiring-monthly/README.md) · [Public cases](en/research/public-ax-cases.md) · [Failure and stop cases](en/research/ax-failure-cases.md) | Data organized so that experience, technology, and competency requirements in postings can be counted |
| Competency map | [Role model](en/roadmap/role-model.md) · [Competency framework](en/roadmap/competency-map.md) · [Seven technical foundations](en/technical-foundations/README.md) | Competency weights confirmed with posting data, and learning resources for each area |
| Practice kit | [AX Desk 10-stage Python labs (116 tests)](labs/README.md) · [Korean AX Skills & DocOps Capstone (39 tests)](en/capstone/README.md) · [P1–P5 exit criteria](en/projects/README.md) · [Workflow cases](en/case-studies/README.md) · [Runnable synthetic VOC example](en/case-studies/beauty-d2c-voc/README.md) | Standalone repository starter templates for individual P1–P5 projects |

The five roadmap steps below follow these three in learning order.

## What does an AX Engineer do?

The work does not end when a prototype runs. A workflow transition is complete only when the people who will check outcomes and run operations are named and can safely take over.

```mermaid
flowchart LR
    D["Discover<br/>bottlenecks, users, constraints"] --> R["Redesign<br/>what to remove and where AI fits"]
    R --> B["Build<br/>a small scope, end to end"]
    B --> O["Operate<br/>deploy, evaluate, recover"]
    O --> A["Adopt<br/>business use and handoff"]
    A --> S["Standardize<br/>reuse in the next workflow"]
    S -->|"Lessons from operations"| D
```

| What the role does | What it does not decide alone |
|---|---|
| Finds workflow bottlenecks and sets technical scope | Company-wide AI strategy and outcome targets |
| Connects data and systems, then builds and deploys directly | Source-of-truth definitions in place of data owners |
| Builds evaluation, security, observability, and recovery | Risk exceptions in place of security and legal owners |
| Designs business adoption and operational handoff | Permanently taking over users' manual work |

[Read the role model](en/roadmap/role-model.md) · [Roles observed in job material](en/research/ax-engineer-role-review.md) · [Roles explained through postings](en/research/hiring-signals.md) · [Monthly hiring snapshot](en/research/hiring-monthly/README.md)

## Find your starting point

Every route begins with P1. Prior experience does not waive the exit criteria for any stage.

| Where I am now | Read first | Example first artifact |
|---|---|---|
| Little or no development experience | [Entry route 1](en/learning-paths/entry-routes.md#1-little-or-no-development-experience) → [P1](en/projects/01-safe-assistant.md) | An assistant that answers from a public manual with sources, or declines to answer |
| Web, backend, or data development experience | [Entry route 2](en/learning-paths/entry-routes.md#2-existing-developers-moving-into-ax-work) → [AX Engineer path](en/tracks/ax-builder.md) · [AX Desk Labs](labs/README.md) | A synthetic request-classification service with evaluation, approval, and security tests |
| Strong domain knowledge, limited development experience | [Entry route 3](en/learning-paths/entry-routes.md#3-people-with-domain-expertise) → [Business practitioner guide](en/tracks/business-practitioner.md) | A review table of missing evidence for synthetic expense requests |
| Terms such as API, RAG, and MCP are unfamiliar | [Non-developer glossary](en/start-here/non-developer-glossary.md) | Understanding what API, RAG, and MCP look like in daily work |
| I want to run code first | [AX Desk 10-stage Labs](labs/README.md) · [Synthetic VOC runbook](en/case-studies/beauty-d2c-voc/RUNBOOK.md) | 116 passing lab tests, 39 skills/capstone tests, and reproduced VOC output (no external account or API needed) |

If you are unsure which decisions you will actually own, regardless of title, start with the [persona selector](en/start-here/persona-selector.md).

## Roadmap at a glance

```mermaid
flowchart LR
    S1["Step 1<br/>Understand the role"] --> S2["Step 2<br/>Seven technical foundations"]
    S2 --> S3["Step 3<br/>Eight-stage workflow transformation"]
    S3 --> S4["Step 4<br/>Projects P1-P5"]
    S4 --> S5["Step 5<br/>Broaden your range with cases"]
```

Each step lists documents to read and items to check yourself. The checks are questions to answer before moving on; they do not certify proficiency.

### Step 1. Understand the role

Learn the responsibilities of an AX Engineer and how role scope differs between companies. Job material is a dated research record, so check the original posting for current availability.

| Document | What you get |
|---|---|
| [Role model](en/roadmap/role-model.md) | Scope of responsibility, three operating models, and role boundaries |
| [Public role review](en/research/ax-engineer-role-review.md) | How postings divide discovery, implementation, operations, and business support |
| [Competency framework](en/roadmap/competency-map.md) | Eight areas: business value, workflow, data, integration, AI, operations, adoption, organizational learning |
| [Proficiency criteria](en/roadmap/proficiency-levels.md) | How Foundation → Builder → Operator → Lead are judged |

- [ ] I can explain what an AX Engineer does and what the role does not decide alone.
- [ ] I can take one posting and say whether it leans toward discovery, implementation, operations, or support.

<!-- hiring-monthly:start -->
**Monthly hiring snapshot (December 2026)**: 181 Korean AX, AI Agent, and FDE postings that opened between 2026-11-28 and 2026-12-27, collected from JobKorea. As of 2026-12-27, 181 were open and 0 closed.

| Type | Postings | Open |
|---|---|---|
| AX | 73 | 73 |
| AI Agent | 66 | 66 |
| FDE | 42 | 42 |

Reposts and project postings are mixed in, so these are not unique vacancies; counts reflect the 2026-12-27 snapshot and individual deadlines close afterward. The list is updated monthly. For per-posting responsibilities and requirements, see [AX roles explained through job postings](en/research/hiring-signals.md). [Full December 2026 list](en/research/hiring-monthly/2026-12.md) · [Collection criteria](en/research/hiring-monthly/README.md) · Archive: [November 2026](en/research/hiring-monthly/2026-11.md) · [October 2026](en/research/hiring-monthly/2026-10.md)
<!-- hiring-monthly:end -->

The [supplemental hiring records](research/hiring-additions.json) cover 85 postings checked from 2026-11-27 through 2026-12-14. Some are overseas or lack an application start date, so the monthly counts stay separate.

### Step 2. Learn the technical foundations

Rather than memorizing product names, build the judgment to decide **when to choose an approach and what to test**. If a simpler approach meets the success criteria, keep it.

| Area | Key question |
|---|---|
| [Software and APIs](en/technical-foundations/software-and-api.md) | Can existing systems be connected without losing state, permissions, and failure handling? |
| [LLM foundations](en/technical-foundations/llm-foundations.md) | Can model nondeterminism, context, cost, and limits be translated into workflow conditions? |
| [Agent systems](en/technical-foundations/agent-systems.md) | Can you justify iterative reasoning and define stop and memory boundaries? |
| [Tool calling and MCP](en/technical-foundations/tools-and-mcp.md) | Can validation, policy, permission, and approval sit between model output and action? |
| [Evaluation and testing](en/technical-foundations/evaluation-and-testing.md) | Can normal, edge, and failure cases judge changes consistently? |
| [Production operations](en/technical-foundations/production-operations.md) | Can quality, cost, latency, and failure be detected, stopped, and recovered? |
| [Security and privacy](en/technical-foundations/security-and-privacy.md) | Can data and action authority be controlled across the lifecycle? |

- [ ] I can justify choosing among rules, search and classification, drafting, execution after approval, or an agent.
- [ ] I can build an evaluation set from normal, edge, and failure inputs and rerun the same evaluation.

[All seven technical foundations](en/technical-foundations/README.md)

### Step 3. Learn the sequence for changing a workflow

Work through eight stages, from choosing a workflow to operating and reusing it. When operations reveal a new constraint, return to an earlier stage.

1. [Goals and boundaries](en/delivery-lifecycle/01-outcomes-and-boundaries.md)
2. [Understand the current workflow](en/delivery-lifecycle/02-workflow-discovery.md)
3. [Redesign the workflow](en/delivery-lifecycle/03-process-redesign.md)
4. [Data and context](en/delivery-lifecycle/04-data-and-context.md)
5. [Execution rules and controls](en/delivery-lifecycle/05-execution-contracts.md)
6. [Production deployment](en/delivery-lifecycle/06-production-deployment.md)
7. [Workflow transition and role change](en/delivery-lifecycle/07-adoption-and-change.md)
8. [Standardization and scale](en/delivery-lifecycle/08-standardization-and-scale.md)

- [ ] I can map the current flow, waits, exceptions, and handoffs of the workflow I chose.
- [ ] I can separate steps to remove, steps people judge, and steps where AI helps.

[Eight-stage overview](en/delivery-lifecycle/README.md) · [Organization readiness](en/start-here/organization-readiness.md) · [Korean organizational conditions](en/research/roadmap-benchmark-review.md)

### Step 4. Build artifacts through projects

Expand scope in order, starting from P1. Use the organization track when you have access, or the public-simulation track when you do not. The goal is to retain **evaluation, approval, failure, and recovery records**, not only code.

| Practice | Target artifact | Evidence needed before the next stage |
|---|---|---|
| [P1 · Safe assistant](en/projects/01-safe-assistant.md) | Assistance with sources, refusal conditions, and evaluation | Normal, edge, and failure evaluation with independent review; no external actions |
| [P2 · Accountable approval](en/projects/02-human-approved-workflow.md) | Simulated execution recording approval, rejection, and cancellation | Approval target and version, approver authority, blocked approval bypass |
| [P3 · Sandbox integration](en/projects/03-sandbox-integration.md) | Isolated integration with duplicate and failure-test records | Duplicate and partial-success handling; executed stop, recovery, and manual-fallback records |
| [P4 · Operating pilot](en/projects/04-production-pilot.md) | Acceptance and recovery records from limited operations or an executed simulation | Operational, cost, and workflow measures; incident response and handoff |
| [P5 · Reuse in a second workflow](en/projects/05-second-workflow-reuse.md) | What was reused and decisions to retain, revise, or retire it | Results of reuse in a second workflow |

These are learning targets. Do not present simulations as organizational operating experience.

[Practice and exit criteria](en/projects/README.md) · [12-week practice path](en/learning-paths/12-week-practice.md) · [AX Desk 10-stage Python Labs](labs/README.md)

### Step 5. Broaden your range with cases

Compare systems of record, approval points, and failure handling across 15 workflow cases, including VOC analysis, meeting follow-ups, employee access, card expenses, and inventory exceptions. Use them to choose a first task or find conditions that differ from your own workflow.

Runnable example: **1** · Design documents: **14** · [Workflow cases and implementation scope](en/case-studies/README.md)

The runnable example uses synthetic data and rule-based code to implement partial P1 functionality. Its implemented scope and what remains unproven are described in the [example overview](en/case-studies/beauty-d2c-voc/README.md#current-execution-evidence). The separate [catalog of 40 Korean and international public cases](en/research/public-ax-cases.md) examines workflows and reported outcomes from outside organizations, with evidence and limitations. The [16 public failure and stop cases](en/research/ax-failure-cases.md) record what each organization tried to change and why it stopped, with a capstone design checklist. Read them before choosing a capstone workflow. Each case document lists its linked failure cases and the items to check under `Failure-case check`.

<details>
<summary>One runnable example: why a classification can still need more information</summary>

> “The pump will not press, so I cannot get the contents out.”

This is a translation of synthetic VOC `voc-006`. It is classified as a packaging issue (`packaging`), but the missing product ID flags it for further review (`review_required`). Explaining what was classified and what information is still needed is part of AX engineering.

Write one line for why this inquiry needs further review and one for what the reviewer should confirm. You can reproduce it yourself with the [runbook](en/case-studies/beauty-d2c-voc/RUNBOOK.md).

</details>

## Build the learning site

With Node.js 26, run `node --test training/site/engines/smoke.test.mjs` from the repository root to check cell order and output formatting without course data or third-party packages.

For the [full site](training/site/README.md), use Node.js 26, npm, and Python 3.11. The build reads the roadmap from this checkout and verifies exercises using Pyodide and PGlite. The first build downloads dependencies. On macOS or Linux, run these commands from the repository root.

```bash
cd training/site
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy==2.2.6 pandas==2.2.3
npm ci
npm run typecheck
npm run build
python3 -m http.server 8766 --bind 127.0.0.1 --directory out
```

Open `http://127.0.0.1:8766/`. If an exercise fails, report the chapter URL, steps, expected result, and actual output in an [issue](https://github.com/woogi-kang/ax-engineer-roadmap/issues).

All first-party content and software in this repository—the roadmap, research, `labs/`, `skills/`, `capstone/`, web platform code, practice engines, and all course materials in `training/` (slides, quizzes, examples, and PDFs)—are distributed under the [MIT License](LICENSE). Third-party fonts, icons, logos, and dependencies retain their own licenses as listed in [NOTICE.md](NOTICE.md).

## Working templates

These forms capture decisions, responsibilities, and verification results that are easy to miss when changing a workflow. Trim them to the workflow's risk and size.

| When to use | Template |
|---|---|
| Finding candidate workflows | [Workflow discovery card](en/toolkit/workflow-discovery-card.md) · [Use-case scorecard](en/toolkit/use-case-scorecard.md) |
| Agreeing on goals, permissions, approvals, and stop criteria | [Workflow execution rules](en/toolkit/execution-contract.md) |
| Testing small and recording results | [Experiment card](en/toolkit/experiment-card.md) · [Evidence ledger](en/toolkit/evidence-ledger.md) |
| Writing up results as a case | [Case-study template](en/toolkit/case-study-template.md) |
| Reusing work in a second workflow | [Reusable skill card](en/toolkit/reusable-skill-card.md) · [UI integration checklist](en/toolkit/ui-integration-checklist.md) |

How to share responsibilities with business, leadership, data, security, and operations partners is covered in [Collaboration roles](en/tracks/README.md).

## Frequently asked questions

<details>
<summary>Can I become an AX Engineer without a development background?</summary>

Domain experts can first join as collaborators who own workflow criteria and acceptance review. To move into engineering, prepare separately for running code, fixing errors, and reproducing tests, then start by implementing P1. The [entry routes](en/learning-paths/entry-routes.md#3-people-with-domain-expertise) compare both options.

</details>

<details>
<summary>Can I practice without company data or operational access?</summary>

Yes. The first P1 exercise uses only public or synthetic data and does not change external business systems. Without organizational conditions, P4 can also run as a public simulation. Do not present simulation results as real user adoption or organizational outcomes.

</details>

<details>
<summary>How long does it take? Will it get me a job?</summary>

The [12-week practice path](en/learning-paths/12-week-practice.md) is an example schedule for organizing assignments. It does not guarantee proficiency by a certain time or employment. Proficiency is judged by responsibilities taken on and results verified, not by time spent or number of tools.

</details>

<details>
<summary>Can I use AI coding tools?</summary>

Yes. You still need to explain the inputs, outputs, and reasons for failure yourself, and be able to rerun the same evaluation.

</details>

<details>
<summary>If I practice alone, who decides whether I pass?</summary>

A reviewer who did not take part in implementation should check the results with new inputs. If you cannot find a reviewer, keep only your self-check results and hold the pass decision.

</details>

## Source principles and participation

Runnable examples, design targets, and outside organizations' reports are distinguished. Source verification dates and limitations are recorded in the [research documents](en/research/README.md), and changes appear in the [changelog](en/CHANGELOG.md). If you find something missing or wrong, let us know through an issue or pull request.

[Contribute](en/CONTRIBUTING.md) · [Questions and support](en/SUPPORT.md) · [Source policy](en/research/source-policy.md) · [Governance](en/GOVERNANCE.md) · [Security](en/SECURITY.md) · [Code of conduct](en/CODE_OF_CONDUCT.md)

Latest release: `v0.7.0` · Previous release: `v0.6.0` · [MIT License](LICENSE)
