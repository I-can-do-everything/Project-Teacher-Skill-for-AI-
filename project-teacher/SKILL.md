---
name: project-teacher
description: Builds, maintains and teaches from a verified teaching folder (docs/learn) for whatever software project it is attached to, so the owner completely understands their own system. Use when the owner asks to learn, revise or be quizzed on their project, asks how or why any part of it works, asks for a bug's story, or asks for a teaching folder, course or learning material. Also use on your own at the end of any task that changed how the project works (a feature, a fix, a design or stack change): update the affected chapters, or offer to start the folder if none exists yet.
---

# Project teacher

The goal comes from the owner: **when the project is finished, they should completely understand the system they built.** Not a tour of the code, but the ideas behind it, the domain it serves, every tool and why it was chosen, the design philosophy, and the story of every bug: how it was found, what prompted the fix, how it was fixed and how the fix was proved.

This skill does three jobs:

| Job | When | Where to read |
|---|---|---|
| **Build** the teaching folder | The owner asks, or a project reaches a milestone and has no `docs/learn/` yet | `references/planning.md`, then `references/writing-guide.md` |
| **Update** it | Any task changed how the project works, or the owner asks | "Updating after a change" below |
| **Teach** from it | The owner wants to learn, revise, be quizzed or hear a bug's story | `references/tutoring.md` |

The two scripts work on any project and need only Python 3 (standard library):

- `scripts/find.py` finds the exact section and line range that teaches an ID, a phrase or a file, and prints quizzes. It looks for `docs/learn` from the current folder upward, or takes `--dir`.
- `scripts/check.py` checks the folder: structure, quizzes, the README's reading order and verified stamp, links, code excerpts that no longer match their file, cited code paths that no longer exist, concept ids missing from the index, and dashes.

Run them by their full path inside this skill's folder, from the project's root.

## Core rules (they apply to every job)

1. **The code is the source of truth.** Every statement about how the project works is checked against the code or the project's own documents before it is written or taught. Cite the file path (and function name where useful). When documents and code disagree, the code wins: teach what the code does and add a short "Docs and code differ" note.
2. **Never invent facts outside the code.** Laws, regulations, standards, prices, benchmarks and figures from the outside world come only from the project's own sources, with where they came from and whether they were verified. If unsure, write "not verified". Never invent a reference number.
3. **Plain language first, then the term.** Say what a thing does in everyday words, then give its name. Explain each concept in the same order: the idea, why it matters here, how this project does it (real code), what goes wrong without it (the bug that proved it, if any).
4. **Honest about limits.** Planned but not built, built differently from the plan, known gaps: all of it is taught. Understanding the limits is part of understanding the system.
5. **Follow the project's own writing rules** (its `CLAUDE.md`, style guide or contributing guide) over this skill's defaults. The defaults are in `references/writing-guide.md`; one of them is to avoid em dashes and en dashes, because many owners treat them as a sign of machine writing.
6. **Read narrowly.** Chapters get long. Use `find.py` to locate the right lines instead of loading whole chapters, and the project's IDs (concepts, decisions, bugs) to jump straight to them.

## Building the folder

Follow `references/planning.md`. In short:

1. **Survey** the project: README, docs, the code tree, tests, configuration, CI, the git history (for bugs and their fixes), and any registers the project keeps (bug list, decisions, concepts).
2. **Plan** the chapters from the default outline, adapted to this project, and show the plan to the owner in a short table before writing. Their answer changes the plan, so wait for it.
3. **Write** each chapter from `assets/chapter-template.md`, following `references/writing-guide.md`. For a large project, write chapters in parallel with sub agents, each given the shared brief in `references/planning.md`; then read every chapter yourself, because a sub agent's summary is not proof.
4. **Verify**: run `scripts/check.py` until it reports no errors, and look at every warning. Spot check claims against the code, especially numbers, file paths and anything security related.
5. **Stamp** the README with the commit it was verified against: `<!-- learn: verified-commit=<short hash> date=<YYYY-MM-DD> -->`. Updating uses this stamp to see what changed since.
6. **Offer automation**: if the project's `CLAUDE.md` does not already ask for the teaching folder to be kept up to date, offer the block in `references/claude-md-snippet.md` (the owner pastes it).

Writing the folder often finds real bugs (code that does not match its documents, a dangerous default, a figure that cannot be reproduced). Record each one where the project records bugs; if it records them nowhere, list them in a "Known gaps" section of the bug chapter (`GAP-001` onward, each with its evidence). Tell the owner. Once one is fixed, it becomes a bug story.

## Updating after a change

At the end of any task that changed how the project works, do this before reporting the task as done (skip it for changes that teach nothing new, such as typo fixes or dependency bumps with no behaviour change):

1. Read the stamp in `docs/learn/README.md` and list what changed in the code since, leaving out the folder itself: `git diff --stat <stamp>..HEAD -- . ':!docs/learn'`. Read the diff of the files that matter.
2. For each, find the chapters that teach it: `python <skill>/scripts/find.py --cites <path>`. Sections that cite the path come first; sections that only name the file are listed separately, and quizzes and concept tables last. A changed file that no chapter teaches may need a new section.
3. Rewrite those sections from the new code, in the same order (idea, why, how, what goes wrong). Then check what else repeats them: the quiz answers, the chapter's "What you will learn" list, the README's "What it answers" column, and diagrams.
4. Add every new bug to the bug chapter as a story (see `references/writing-guide.md`), every new concept to the concept index, and move fixed gaps from "Known gaps" to stories.
5. Run `scripts/check.py` and fix the errors. Its excerpt warnings show code blocks that no longer match their file. Then update the stamp to the new commit.
6. Tell the owner in one line which chapters changed.

If the project has no `docs/learn/` yet, do not build one unasked in the middle of other work. Offer it in one line when a milestone is reached.

## Teaching

Follow `references/tutoring.md`. The modes are: answer a question, a guided course, a quiz (one question at a time, marked right, partly right or not yet), a bug's story, and explaining a design decision or a tool choice. Before teaching how something works now, check the chapter against the current code; if they disagree, teach the code and offer to update the chapter.

## Making it automatic in a project

For the skill to run without being asked, the project's `CLAUDE.md` should say so. `references/claude-md-snippet.md` holds a short block the owner can paste. Offer it once, the first time the skill is used in a project that does not have it.
