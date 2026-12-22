# Producing one lesson

[한국어](COURSE-WORKFLOW.md) · [Lesson 88 example](88-react-state-effect/README.md) · [Student catalog](https://axroadmap.com/lectures/)

**Choose the topic → produce slides and PDF → write the companion lesson and exercises → review content → upload the PDF → test the site → verify the release**

A student on a phone should see slides first, scroll down to understand a difficult step and change the example themselves. Review the source, explanation, questions and release metadata together in one PR.

> Before the first migration, read [One-time cutover](#one-time-cutover). Use steps 1–7 for regular releases.

## Request to give Claude

Fill in the brackets. For a local draft, stop after the development preview and first review.

```text
Follow training/COURSE-WORKFLOW.md to produce one lesson.
Topic and audience [topic / what students already know].
After class, students should be able to [independent, observable task].
Use [example] to explain [common misconception or actual question].
Scope [local draft / R2 upload and PR / through authorized production release].

Check adjacent lessons and decide what to defer. Produce slides and PDF first,
then write explanations for each part and a prediction exercise.
First compare every page against the explanation and actual output.
Then interact with the mobile and desktop versions. Report the stage reached,
page counts, links and any failed or unrun checks separately.
```

| Change | Work required |
| --- | --- |
| New lesson | Complete all steps, including numbering, listing, publication date, cover and search. |
| Slides or speaker notes | Rebuild HTML and PDF. Recheck explanations, questions, images and links from the first affected page onward. |
| Commentary, practice or quiz alone | Skip the upload if the deck and PDF are unchanged. Refresh part images if the outline changed. |
| PDF rendering alone | Regenerate the PDF, compare every page with the HTML, upload and test both buttons. |

## 1. Choose the topic and number

- Check `git status` for work in progress and start a branch from the latest `dev` of `ax-engineer-roadmap`. Open the PR into `dev` as well; after it merges, check the result on dev.axroadmap.com. Assign numbers and folders before working in parallel. Have one editor reconcile shared catalogs.
- Read the [course rules](CLAUDE.md), the [chapter scopes](scope/README.md) and neighboring lessons. Identify prerequisites, the goal and what to defer. A testable goal might be “Fix the button so one click adds two drinks and explain why it works.”
- Append numbered lessons without changing existing paths. Record the scope and boundaries in `scope/<folder-name>.md`. Use `extras/topic` for supplementary material. For both types, copy the [README template](templates/chapter-README.md) as `README.md` into the new folder. Paths below are relative to `training/` unless stated otherwise.

### Setup

Start at the repository root with Node.js 26 and Python 3.11. Run once per environment. Recheck the extra Playwright install after running `npm ci` again.

```bash
cd training/site
npm ci
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy==2.2.6 pandas==2.2.3
npm install --no-save --package-lock=false playwright
npx playwright install chromium
```

Continue in the same shell. In a new shell, enter `training/site`, activate the environment and reset these variables. Replace the lesson 88 folder and HTML filename with the target’s `dir` and `slides` values from `curriculum.json`. Extras use the full path, such as `LESSON=extras/agent-harness`.

```bash
export NODE_PATH="$PWD/node_modules${NODE_PATH:+:$NODE_PATH}"
COURSE="$(cd .. && pwd)"
LESSON=88-react-state-effect
HTML=react-state-effect-slides.html
PDF="${HTML%.html}.pdf"
REVIEW="$(mktemp -d)"
```

If you need the previous PDF, set up the credentials in step 5 and run `npm run pdf -- restore "$LESSON"` before changing the HTML. A modified HTML hash prevents restoration.

## 2. Build slides and PDF around a running example

1. Start where a familiar approach fails. Show the overall flow, run a minimal example, change one condition and compare outcomes. End with common errors and applications.
2. Give each slide one purpose. Split decks over 40 slides or six parts. Follow the [design](tools/DESIGN.md) and [motion](tools/HIGHLIGHT.md) rules. Make the final state intelligible in print.
3. Follow the lesson README’s `## 강사용` instructions to run the example and generate `slides/`. Record reproducible instructions for new lessons. Inspect paths such as `PROJ` and use disposable copies because some demos replace project files.
4. Follow `order` in `slides/deck.json`. Write the instructor’s explanation and questions in each slide’s `<aside>`. Generate both formats from the same source.

```bash
cd "$COURSE/$LESSON"
node "$COURSE/tools/build_player.js" slides "$HTML"
node "$COURSE/tools/export.js" slides "$PDF"
node "$COURSE/tools/check.js" slides "$REVIEW/raw"
node "$COURSE/tools/boxcheck.js" slides
node "$COURSE/tools/playshots.js" "$HTML" "$REVIEW/played"
```

## 3. Write a lesson students can use independently

**The lesson folder’s README is the web lesson.** Start with the question a student might ask at that slide. Compare the expected and observed results, identify the line responsible, then show how to test a change. Use conversational Korean. Group adjacent slides that answer a single question.

### Lesson 88, pages 11–12

> **Why did one click add just one drink?**
>
> The screen shows zero. Both calls to `setQty(qty + 1)` in the click handler read the same zero. Each requests a new quantity of one.
>
> Change both calls to `setQty(prev => prev + 1)`. The first calculation turns zero into one and the second receives that one and returns two. One click now adds two drinks.
>
> Predict the results if you start at three, then try it. The two versions give four and five respectively.

### Headings used by the site

| README section | Expected content |
| --- | --- |
| `## 학습 목표` and `## 시작하기 전에` | Bulleted objectives, prerequisites, files and starting state. |
| `## 구성` | Use the exact headers `파트`, `쪽`, `내용`. A range like `20~25` links to its first slide. Include the cover and closing slide. |
| `## 핵심 개념` | Questions, causes and comparisons using the same input. Break long explanations into examples and diagrams. |
| `## 실습` | Files, steps, expected output and a variation. Use language tags for code and separate blocks for output. The interactive exercise appears immediately before this heading. |
| `## 명령어 요약` and `## 문제 해결` | When to use a command, actual error message, cause, fix and how to confirm success. |
| `## 강사용` | Put reproduction details last. Everything from this heading onward stays out of the web lesson but remains public in Git. |

### Folders students download

When a README links to a folder, as in `[시작 파일](./start/)`, the site turns the link into a zip download. Only four folder names work: `start`, `src`, `project`, and `data` (including a folder directly under it, such as `data/manual`). Links to a single file or to any other folder stay as they are. Extras use the same names under `training/extras/<name>/`.

- `start` unpacks straight to paths inside the app, such as `src/App.tsx`. Include only the files students copy over their app folder.
- `src`, `data`, and `project` unpack with the folder itself, as in `src/…`. `project` keeps its folder because the lessons move it as a whole, for example `cp -r project ~/cafe-app`.
- The zip holds only files tracked by Git, so run `git add` on new files. Korean names, `.gitignore`, and `.github/` are included. `node_modules`, `.venv`, and `__pycache__` are left out.
- The build stops when the folder is missing or empty, or when it contains a file for secret values such as `.env` or `.env.local`. A `.env.example` that lists only names is allowed.
- The downloaded file name starts with the lesson folder, as in `90-react-filter-start.zip`. Finder hides files that start with a dot, so if there are any, give students a command such as `unzip -o ~/Downloads/123-issue-planning-start.zip -d ~/practice/cafe-app`.

### Prediction exercise

Add one entry per lesson to [experiments.json](site/content/experiments.json). Lesson 88’s page 20 exercise asks whether filtering or updating the browser tab title comes first. It covers a different question from pages 11–12.

- Set `page` to the relevant slide. Explain what to watch and why in `name` and `why`. Provide at least two `frames`, with one value per label in `labels`.
- Supply `ask`, `answer`, `wrong` and `hint`. Use `try` and `check` for a variation and the reasoning behind its answer. Identify any changed assumptions.
- Use `lab` only for an implemented interaction. Numbered lessons can add [practice](site/scripts/practice/README.md) and [quizzes](site/README.md#확인-문제) via `practice.json` and `quiz.json` as appropriate.

## 4. Register the lesson and review its content

| File | Check |
| --- | --- |
| [curriculum.json](curriculum.json) | Regular lessons use `chapters` and `stages[].groups` ranges. Check titles, tracks, levels, goals, folder and deck filenames. Supplementary lessons use `extras` with a folder, filename, title, summary and related lessons. |
| [course-display.json](site/content/course-display.json) | Update `shortGoals` and display ranges. Entries at the same `stages` index take precedence. |
| [course-source.json](course-source.json) | Record the first publication date of numbered lessons under `published` as `YYYY-MM-DD`. Preserve dates when editing. |
| [experiments.json](site/content/experiments.json) | Use the lesson folder or `extras/topic` as the key. Recheck question and review links after reordering slides. |

Refresh covers and part images for new lessons and changed decks or outlines. Both capture commands take only the last folder name, including for extras. Skip those two commands for commentary-only changes.

```bash
cd "$COURSE/site"
npm run covers -- "${LESSON##*/}"
node scripts/shoot-parts.mjs "${LESSON##*/}"
npm run dev
```

Check the following, then stop the dev server. Fix discrepancies at the source and regenerate affected outputs. Record the page range, explanation heading, expected and observed results and corrections.

- [ ] Compare every slide, including the cover and recap, against the speaker notes, PDF, outline and commentary.
- [ ] Inspect every page at 1920×1080. Compare the initial, intermediate and final states of animations with the PDF. Investigate layout warnings from `check.js` visually and check for `no text leaves its box` from `boxcheck.js`.
- [ ] Follow the exercise from the student’s starting files. Test both answers and reproduce the error and fix. Show the instructor the same slide before and after edits.

## 5. Upload the reviewed PDF to R2

Run this step for new lessons and changed HTML or PDFs. Skip to step 6 for commentary alone.

Public Git contains the HTML, sources, lesson, examples, images and [manifest](pdf-manifest.json). The private bucket `axroadmap-course-pdfs` holds PDFs. After deployment, the site makes the listed PDFs available to everyone.

Set `CLOUDFLARE_ACCOUNT_ID` and a bucket-scoped `CLOUDFLARE_API_TOKEN` locally. Verify and restore need read access. Publishing requires read and write access. Keep tokens out of the repository and reports.

```bash
cd "$COURSE/site"
npm run pdf -- publish "$LESSON"
npm run pdf -- verify "$LESSON"
```

The upload verifies the downloaded bytes and SHA-256 before recording HTML and PDF hashes. New lessons and changed HTML need the updated manifest before README validation and builds can pass. **The upload alone does not update production.**

- Restore a missing PDF with `npm run pdf -- restore "$LESSON"`. Existing edits are preserved. Omit the folder from `verify` or `restore` to process all lessons.
- On mismatch, check the folder and build times. Regenerate from verified sources instead of editing hashes by hand. Serialize uploads that write to the same manifest.

## 6. Build and test interactions

Use the first terminal. Restore any missing PDFs needed for local download tests.

```bash
cd "$COURSE/site"
python3 ../tools/build_readme.py
python3 ../tools/build_readme.py --check
python3 scripts/test_ax_projects.py
node --test engines/smoke.test.mjs
npm run typecheck
npm run build
npm run preview
```

The generator owns tables and navigation inside `<!-- curriculum:… -->` blocks. Keep commentary outside them. Builds and CI work without local PDFs or R2 credentials, so downloads need a separate test.

In another terminal, start at the repository root and set the correct lesson folder. Preview defaults to port 4178 while the QA scripts default to 8766.

```bash
cd training/site
export BASE=http://127.0.0.1:4178
LESSON=88-react-state-effect
SHOTS="$(mktemp -d)"
SHOT="$SHOTS/light" npm run qa -- "$LESSON"
SHOT="$SHOTS/dark" THEME=dark npm run qa -- "$LESSON"
npm run qa:click
```

- [ ] Confirm that at least one target screen ran and that errors, broken links and interaction failures are zero. Run without a filter for shared UI changes.
- [ ] Inspect the light and dark screenshots at 390px and 1440px under `$SHOTS`. Look for a single catalog and search entry, slides before scrolling text, and unobstructed code, tables and controls.
- [ ] Check the actual slide after using the menu, outline and `#slide-N`. Test prediction feedback, review links, exercises and attachments on this lesson. Shared click tests sample specific lessons.
- [ ] Compare both PDF downloads with the manifest by size and SHA-256. Local preview uses the chapter’s PDF. Check the R2 path in the Pages preview.

## 7. Release and verify student URLs

1. Check `git diff --cached --stat` and include the source, explanations, images, catalogs and both review results in one PR. Exclude PDF binaries, tokens and temporary screenshots. Use Git tags for cohort releases if useful.
2. Check `Validate training site` and the Pages preview. For PR-only work, hand over the preview and test results here. For an authorized production release, merge the instructor-reviewed `dev` into `main` and confirm the deployment result.
3. Open the [catalog](https://axroadmap.com/lectures/) signed out. Test `/chapters/folder/` or `/extras/topic/`, search, deep links, lesson, exercises and both PDF buttons before announcing the update.
4. On failure, roll back to the previous healthy deployment and restore matching source and manifest versions. Retain the previous R2 objects under `v1/<PDF SHA-256>/<filename>`.

```text
Lesson / stage reached / PR or commit / preview or production URL
Content review — pages checked out of total, corrections and observed results
R2 — upload and verification result or reason skipped
Interaction review — widths, themes, navigation, practice and downloads
Production — tested URLs, failed or unrun checks and remaining work
```

## One-time cutover

- Before adding more lessons, compare the final import against the old checkout once. Retire this comparison after new lessons are added. Run the commands below from the repository root with both main and develop history available. The comparison accounts for README link changes and the case-sensitive paths in lesson 97 (`Loading` → `loading_uppercase`).
- Connect Pages to the integrated repository. Set root `training/site`, build command `npm run build`, output `out`. Configure the [R2 binding](https://developers.cloudflare.com/pages/functions/bindings/) `COURSE_PDFS` for both preview and production. Deploy `functions/decks/[[path]].js` to serve PDFs under `/decks/`. Static files alone do not serve these PDFs.
- Test in preview, switch the domain, then verify production. Retain the legacy `fullstack-ax-ai-engineer` repository for history and a migration notice. Publish new lessons only from the integrated repository. Archiving preserves public history and [licensing terms](../NOTICE.md).

```bash
git -C ../fullstack-ax-ai-engineer fetch origin main develop
python3 training/tools/check_course_source.py ../fullstack-ax-ai-engineer
```
