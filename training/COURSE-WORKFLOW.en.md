# Producing one lesson

[한국어](COURSE-WORKFLOW.md) · [Python lesson 13 example](24-python-class/README.md) · [Student catalog](https://axroadmap.com/lectures/)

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

**The lesson folder’s README is the web lesson.** Write in conversational Korean and follow "Lesson structure" below. When you explain code, show the output first, then point to the line that produced it. Include the error or wrong value that appears when that line is mistyped. Group slides that belong together into one section.

### Python lesson 13, pages 21–23

> The first parameter of a method is also `self`. Calling `a.discount(200)` passes `a`, the object before the dot, as `self`, so it does the same thing as `Product.discount(a, 200)`. Only the price of `a` drops to 800; `b` stays at 1,200.
>
> If you leave out `self` and write `def intro():`, calling `a.intro()` fails with `takes 0 positional arguments but 1 was given`. The method accepts no arguments but received one.

### Headings used by the site

| README section | Expected content |
| --- | --- |
| `## 학습 목표` and `## 시작하기 전에` | Bulleted objectives, prerequisites, files and starting state. |
| `## 구성` | Use the exact headers `파트`, `쪽`, `내용`. A range like `20~25` links to its first slide. Include the cover and closing slide. |
| `## 핵심 개념` | The text shown in the site’s 강의 tab. Follow "Lesson structure" below. |
| `## 실습` | Files, steps, expected output and a variation. Use language tags for code and separate blocks for output. The interactive exercise appears immediately before this heading. |
| `## 명령어 요약` and `## 문제 해결` | When to use a command, actual error message, cause, fix and how to confirm success. |
| `## 강사용` | Put reproduction details last. Everything from this heading onward stays out of the web lesson but remains public in Git. |

In a bash block that students paste into a terminal, do not put a note after a command, as in `ls -a # hidden files too`. On macOS, zsh reads everything after `#` as part of the command. Put the note in the text or a table outside the block. The build stops when `check-markdown.mjs` finds such a line. For a block that shows the contents of a file such as `.env.example` or `.gitignore`, use that file's language, such as `dotenv` or `gitignore`, instead of bash.

### Lesson structure

Arrange the sections inside `## 핵심 개념` in this order. The opening quote and the objectives are collapsed on the site, so the situation must be described here. [Python lesson 13](24-python-class/README.md) and [lesson 19](176-pytest/README.md) are the models.

1. 실무 상황: one scene from a company or service and the problem it caused, with a result confirmed by the lesson’s code
2. 배우는 내용: a definition in one or two sentences and what students will do
3. 필요한 이유: what changes with and without the technique
4. Two to five body sections titled by the task, such as "값 조회하기"
5. 장단점: a comparison that includes the drawbacks
6. 선택 기준: when to use it and when not to

Do not explain with metaphors. Shared examples follow the [shop example](templates/shop-example.md). Each lesson needs its own scene and first sentence. Read Korean text one sentence at a time and fix it; the automated check alone is not enough. The Korean guide lists the phrases to look for under "자주 나오는 버릇".

### Folders students download

When a README links to a folder, as in `[시작 파일](./start/)`, the site turns the link into a zip download. Only five folder names work: `start`, `src`, `project`, `data` (including a folder directly under it, such as `data/manual`), and `starter` for mini projects. Links to a single file or to any other folder stay as they are. Extras use the same names under `training/extras/<name>/`.

- `start` unpacks straight to paths inside the app, such as `src/App.tsx`. Include only the files students copy over their app folder.
- `projects/<name>/starter/` in a mini project unpacks the same way as `start`. When it holds two or more files, the site builds the zip even if the README has no link to the folder, and the ‘시작 파일 받기’ button on the page downloads it. When it holds one file, the button downloads that file directly.
- `src`, `data`, and `project` unpack with the folder itself, as in `src/…`. `project` keeps its folder because the lessons move it as a whole, for example `cp -r project ~/cafe-app`.
- The zip holds only files tracked by Git, so run `git add` on new files. Korean names, `.gitignore`, and `.github/` are included. `node_modules`, `.venv`, and `__pycache__` are left out.
- The build stops when the folder is missing or empty, or when it contains a file for secret values such as `.env` or `.env.local`. A `.env.example` that lists only names is allowed.
- The downloaded file name starts with the lesson or project folder, as in `90-react-filter-start.zip` and `vocab-quiz-starter.zip`. Finder hides files that start with a dot, so if there are any, give students a command such as `unzip -o ~/Downloads/123-issue-planning-start.zip -d ~/practice/cafe-app`. Git for Windows 2.56.1 ships without `unzip`, so also give the Windows replacement, `/c/Windows/System32/tar.exe -xf` (with `-C` for the target folder).

### Prediction exercise

Turn anything whose state changes step by step into a scene. Each lesson has one file, `site/content/experiments/<folder>.json`. There are five scene types: terminal, code, Git, table and React. Put several scenes in a `scenes` array. Use [lesson 88’s scene file](site/content/experiments/88-react-state-effect.json) as the model: scene 1 follows one click that calls `setQty` twice, scene 2 shows which functions run again, and scene 3 shows when `useEffect` runs.

#### React scenes

Never type the on-screen values by hand. The scene file holds only code and explanations. The screen, state, queued updates and Console for each step are recorded from real React.

1. Write a short component in `code` using syntax the learner already knows. Mark the parts learners can change as `%name%` and list the choices in `knobs`.
2. List the actions and stopping points in `steps`.
   - `do` is a list of actions. `{ "click": "+", "in": "모카" }` presses the + button on the card that contains “모카”. `{ "type": "모" }` replaces the whole value of the input, and `{ "wait": 1000 }` moves timers forward by one second.
   - `at` is a line number, `event` (the moment of the action), `commit` (the moment the screen changes) or `end` (after everything finishes). For a line number, use the line where the statement starts. Show the `end` of one action before starting the next.
   - Use `only` for a step that appears under certain choices. `line`, `label` and `note` can differ by choice with `{ "by": "knob name" }`.
3. Write `ask`, `options`, `answer` and `why` in `cases` for every combination of choices, and put the evidence for the answer in `expect` as shown below. Do not give the answer away in `title`, `why` or `intro`.
4. In explanations, write `{qty}` instead of a number so the recorded value is filled in. Use `{앞.qty}` for the previous step’s value and `{로그}` for that step’s Console output.
5. Record and check with the commands below. Record again after changing code or steps. Recordings go to `site/content/experiments/recorded/` and are committed to Git.

```bash
cd "$COURSE/site"
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON scripts/record-react.mjs "${LESSON##*/}"
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON scripts/check-try.mjs
```

| `expect` | What to write | Passes when |
| --- | --- | --- |
| `screen`, `title`, `log` | One line of screen text, the tab title, or one Console line from this step | The recording contains that line, and the line contains the answer but no other option. |
| `rows`, `calls` | One entry per option. `rows` is the full list of screen lines, `calls` is the list of functions run in this step | Only the entry for the answer matches the recording. Use `null` for an option you cannot write down. |

Add responses by address in `fetch` and starting values for `localStorage` in `storage` to record code that uses a server or saved data. Time then moves only as far as each `wait`. `<select>`, `<textarea>`, `<form>`, checkboxes, `alert` and any code that makes React raise an error or warning cannot be recorded yet. The recorder stops with an error that says why.

Scenes are recorded without StrictMode. If learners will see double calls in development, say so in the scene’s `foot`.

#### Lessons not yet moved to scenes

Add one prediction exercise to [experiments.json](site/content/experiments.json). Delete that entry once the lesson has a scene file.

- Set `page` to the relevant slide. Explain what to watch and why in `name` and `why`. Provide at least two `frames`, with one value per label in `labels`.
- Supply `ask`, `answer`, `wrong` and `hint`. Use `try` and `check` for a variation and the reasoning behind its answer. Identify any changed assumptions.
- Use `lab` only for an implemented interaction.

Numbered lessons keep [practice](site/scripts/practice/README.md) in `practice.json` and [quizzes](site/README.md#확인-문제) in `quiz.json`. Quiz questions should change the values or the situation instead of repeating a case the lesson already answered. Explain each wrong choice in `notes`.

## 4. Register the lesson and review its content

| File | Check |
| --- | --- |
| [curriculum.json](curriculum.json) | Regular lessons use `chapters` and `stages[].groups` ranges. For a lesson whose folder number falls outside the range, add the number to the group's `also` list and place the lesson in `chapters` in learning order. Check titles, tracks, levels, goals, folder and deck filenames. Supplementary lessons use `extras` with a folder, filename, title, summary and related lessons. |
| [course-display.json](site/content/course-display.json) | Update `shortGoals` and display ranges. Entries at the same `stages` index take precedence. |
| [course-source.json](course-source.json) | Record the first publication date of numbered lessons under `published` as `YYYY-MM-DD`. Preserve dates when editing. |
| `site/content/experiments/<folder>.json` or [experiments.json](site/content/experiments.json) | Use the lesson folder or `extras/topic` as the key. Recheck question and review links after reordering slides. |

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

### Korean review

Review every Korean text that goes on the site with the [humanizer-kr](https://github.com/hjongc/humanizer-kr) skill, pinned to commit `5e2dcf88d209214495077918f1c36a54f15542b3`. Use only its Clean up task, keep meaning, numbers, conditions, names, code and commands unchanged, and finish the review before building the slide images. Someone who did not write the text (or a new session) reads every sentence. Dense bullet notes in a lesson become headings and paragraphs.

Leave a record in `training/korean-reviews/` for each lesson or group of texts: the files read from start to finish, who wrote and who read them, how many sentences were read and changed, at least three before/after sentences, and anything skipped. On pull requests to `dev`, CI checks that every text with more than 200 added Korean characters has a record added or updated in the same pull request, and that the “after” sentences appear in the text. CI cannot judge how natural a sentence sounds, so whoever approves the merge reads the samples. The record format and commands are in the [Korean guide](COURSE-WORKFLOW.md#한국어-검토).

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
