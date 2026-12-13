# Writing guide for teaching chapters

The project's own writing rules come first. These are the defaults.

## Voice and style

- Plain English, short sentences, concrete examples. One idea per paragraph.
- Use the project's own running example (its demo data, a sample user, a real request) so numbers and names repeat across chapters and stick.
- Say what a thing does before its name: "a database rule that filters every query so each customer only sees their own rows, which PostgreSQL calls row level security".
- No em dashes and no en dashes (the long dash characters). Use commas, colons, brackets or full stops. Write ranges as "5 to 10".
- No marketing words (powerful, seamless, cutting edge). No filler ("It is worth noting that").
- Markdown that renders on GitHub: tables for comparisons, numbered lists for sequences, `code` for names and paths, fenced blocks for code, Mermaid (` ```mermaid `) or small ASCII diagrams where a flow or a structure is the point.

## How to explain one concept

Every concept gets the same four steps, as subsections when it is large (`### 4.1 The idea`) or as paragraphs when it is small:

1. **The idea.** What it is, in plain words, with an everyday comparison if one fits honestly.
2. **Why it matters here.** The risk it removes or the job it does for this project and its users.
3. **How this project does it.** File paths and function names, and a short excerpt of the real code (at most about 15 lines, copied exactly). Put the file's path in backticks on the line directly above the code block ("`src/money.py`, function `split`:"): `check.py` uses that label to warn when the excerpt stops matching the file. Shorten with a line holding only `...` rather than editing lines. When showing old code on purpose (a bug's before), say so in the label and cite the commit ("`src/money.py` before the fix, at a1b2c3d:"). Walk through what the excerpt does.
4. **What goes wrong without it.** The bug that proved it was needed, by ID, or a concrete failure the reader can picture.

Close the loop with a link to where the idea is used next ("chapter 05 builds on this for approvals").

## Truthfulness

- Check every statement about the project against the code before writing it. Copy excerpts from the file, never from memory.
- When documents and code disagree, teach the code, and add a note:
  > **Docs and code differ.** `docs/design.md` says X. The code (`src/x.py`) does Y. Y is what runs.
- Mark what is planned but not built, and what was planned, then replaced (with what, and why).
- Outside facts (law, regulation, standards, prices, published benchmarks): only from the project's sources, with the source and its verification status. Otherwise "not verified". Never invent a reference number, a date or a threshold.
- Measured numbers (timings, sizes, counts) give the conditions they were measured under and where the measurement lives.

## Chapter structure

Use `assets/chapter-template.md`. Every chapter has, in this order:

1. `# NN. Title` on the first line.
2. "What you will learn": 4 to 8 bullet points.
3. "Before this, read: ..." with links, if it builds on earlier chapters.
4. Numbered sections (`## 1. ...`). Put concept ids in headings where a section teaches one (`## 4. Row level security (CON-095)`), so `find.py` lands on the right place.
5. "Where the docs and the code differ" or "Observations", if there are any.
6. `## Concepts covered`: a table of the concept ids taught, with links to their sections. A bug chapter can call it `## Bugs covered` and list bug ids instead; a chapter that teaches no new concept may list the ones it applies.
7. `## Check your understanding`: 4 to 6 questions, then **one** `<details>` block with the numbered answers (format below).

### The quiz format

Use exactly this layout, so `find.py --quiz` and `check.py` can read it:

```markdown
## Check your understanding

1. A question that needs understanding, not recall?
2. Another question?

<details>
<summary>Answers</summary>

1. The answer to question 1, citing the file or ID that proves it.
2. The answer to question 2.

</details>
```

(`find.py` also reads the older layout of one `<details>` per question with the question in `<summary>`, but new chapters use the layout above.)

Good questions ask "what happens if", "why this and not that", "which part catches this", or "what would break if this line were removed". Each answer is short and cites where the proof is. Answers repeat the chapter's facts, so update them whenever those facts change.

## Bug stories

Every bug, in the order it was found, as a story with five parts. Group bugs into rounds (by milestone or by how they were found) and end each round, and the chapter, with the lessons.

```markdown
### BUG-031. One slow job blocked everyone's uploads

**What went wrong.** The symptom, with the evidence: the error message, the wrong number, the measurement.
**How it was found.** Audit, a test, a screenshot run, a user report, writing this folder, a CI failure.
**Why it mattered.** Who would have been hurt, and how badly.
**The fix.** What changed, in which files, and the design decision if one was made (with its ID).
**How the fix was proved.** The test or measurement that shows it works, by name.

**Lesson.** One sentence the owner can carry to other projects.
```

When bugs come from git history rather than a register, cite the fixing commit's short hash and say so.

## Tech stack entries

For every tool: what it does in one line, why it was chosen here, what else was considered, and what it costs (money, complexity, lock in). Be plain about tools that were planned and never used.

## Design philosophy

Every design decision should follow from what the product does and who uses it. Teach the reasoning: the users, their constraints, the principle, then how each visible choice (layout, colour, type, wording, empty states, errors) follows from it. Cite the files where the design lives (styles, components, tokens).

## Before saving

- `python <skill>/scripts/check.py` has no errors for your files.
- Every code path you cite exists, every excerpt matches the file, every link works.
- No em or en dashes (the checker reports them).
