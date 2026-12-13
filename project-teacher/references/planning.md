# Planning a teaching folder

## 1. Survey the project

Read before planning. Note file paths as you go; every chapter will cite them.

| Look at | To learn |
|---|---|
| `README`, `CLAUDE.md`, `CONTRIBUTING`, everything in `docs/` | What the project is for, who uses it, the owner's own rules and vocabulary |
| The code tree (`git ls-files`, grouped by folder) | The parts of the system and how big each is |
| Entry points (main, server start, CLI, web routes, jobs) | How a request or a run moves through the system |
| Data: schemas, migrations, models, sample data | What is stored, and the rules the data must follow |
| Tests | What the authors thought could break (often the best map of the tricky parts) |
| Configuration, `.env.example`, Docker files, CI workflows, deploy scripts | How it runs, where, and what it needs |
| Dependency files (`pyproject.toml`, `package.json`, `go.mod` ...) | The tech stack, to explain each piece and why it was chosen |
| Registers the project keeps (bug list, fix log, decision log, concepts, glossary) | IDs to cite. Reuse them; never renumber |
| `git log` (messages, and the diffs of commits that say fix, bug, revert, broke, security) | Bugs and fixes when no register exists, and when each part was built |
| Issues and pull requests, if available | More bug stories and the reasons behind changes |

Then answer for yourself, in a few lines each: what problem the project solves; for whom; the one path every user takes (a file uploaded, a request served, a command run); the parts of the system; the domain knowledge it encodes (law, finance, medicine, games, whatever it is); the bugs found so far.

## 2. The default outline

Start from this outline and adapt it. Number chapters `01`, `02` ... in reading order, with short lower case file names (`04-architecture-and-backend.md`).

| # | Chapter | Covers | Keep when |
|---|---|---|---|
| README | Introduction | What the folder is, reading order table, how to use it, the ID scheme, the verified stamp | Always |
| 01 | The big picture | The problem, the users, a running example, one end to end journey through the system, a map of the repository | Always |
| 02 | The domain | The field the software serves, from first principles, and how the code encodes its rules | The project encodes knowledge from outside software (finance, law, health, science, a game's rules). Split into two chapters if large |
| 03 | Data and core logic | The data model and the central algorithms or pipeline, exactly as built | Always |
| 04 | Architecture | How the parts fit: processes, APIs, storage, queues, the life of one request | Always |
| 05 | Security and trust | Who may do what, how it is enforced, secrets, audit, privacy | Any project with users, data or network access |
| 06 | AI | How models are called, how their output is checked, what they may not do | The project uses AI |
| 07 | Feature chapters | One chapter per major feature not covered above | Large features deserve their own chapter |
| 08 | Interface and design | The UI or CLI, its structure, and the design philosophy: every visual choice explained by what the product does and who uses it | The project has an interface |
| 09 | Tech stack | Every tool and library: what it does, why it was chosen, what was considered, what was planned and dropped | Always |
| 10 | Running, testing and deploying | Local setup, configuration, tests, CI, hosting | Always |
| 11 | Bugs | Every bug as a story, in the order found, grouped into rounds, with the lessons | Always. Split into parts when there are many (for example an audit, then bugs found while building) |
| last | Concept index | Every concept with the chapter that teaches it, then a glossary of abbreviations | Always |

Adapt freely: a library has no deployment chapter but needs one on its public API; a game needs chapters on the game loop and the rules; a data science project needs one on the data and one on the method and its validation. Keep chapters focused enough that one is a sitting of reading.

Show the owner the planned table (number, title, one line on what it answers) and ask for changes before writing.

## 3. Concepts and IDs

- If the project already numbers concepts, decisions or bugs (`CON-012`, `DEC-004`, `BUG-031`, `ADR-7` ...), cite those IDs everywhere.
- If it does not, number concepts yourself in the concept index (`CON-001` onward, in the order they are first taught) and cite them in the chapters. Number bugs the same way (`BUG-001` onward, in the order they were fixed), cite the commit that fixed each (one commit may fix several), and say the stories were reconstructed from git history. Problems found but not fixed go in a "Known gaps" section of the bug chapter (`GAP-001` onward). Suggest to the owner that the project keep a bug register and a decision log from now on.
- Every chapter ends with "Concepts covered": the concept ids it teaches and where.

A concept is anything the owner must understand to understand the system: a domain idea (double entry bookkeeping), a technique (row level security, optimistic locking, retrieval augmented generation), a design principle (fail closed), a tool (PostgreSQL, React). Aim to cover each one properly once, and link to it elsewhere.

## 4. Writing in parallel

For more than about five chapters, give each chapter (or pair) to a sub agent with this brief, filled in. Give each agent a disjoint set of files so none edits another's chapter.

```text
You are writing chapter <NN> "<title>" of the teaching folder for <project>, at <repo path>/docs/learn/<file name>.
Read <repo path>/CLAUDE.md (or README) first: it holds the owner's rules, which override these.

Who reads it: the project's owner. The goal is that they completely understand the system. They are
technical but not an expert in every area, so teach from first principles, then show exactly how this
project does it in code.

This chapter covers: <the topics from the plan, and the concept ids assigned to it>.
Other chapters (link to them, do not repeat them): <the list of file names and one line each>.

Follow the writing guide at <skill path>/references/writing-guide.md and the template at
<skill path>/assets/chapter-template.md exactly. Check every statement about how the project works
against the code; cite file paths; where documents and code disagree, the code wins and you say so.
Never invent outside facts (laws, standards, figures); take them only from the project's sources, with
their verification status, or write "not verified".

Write only your assigned file. Do not edit other files, run git commands or change any data. Reading
files, running read only commands and the test suite is fine.

When done, run: python <skill path>/scripts/check.py --dir <repo path>/docs/learn, and fix every error
in your own file. Reply with: the file, its line count, the concept ids covered, and every place where
documents and code disagreed or a fact could not be verified.
```

When the agents finish, read every chapter yourself. Check the claims that matter most (numbers, file paths, security, anything regulatory), look for overlap and contradictions between chapters, then write the README and the concept index last, from the finished chapters.

## 5. Finishing

1. `python <skill>/scripts/check.py` reports no errors, and every warning has been looked at.
2. The README has the reading order table and the stamp `<!-- learn: verified-commit=<short hash> date=<YYYY-MM-DD> -->`.
3. Bugs found while writing are recorded where the project records bugs (or in the bug chapter's "Known gaps"), and the owner has been told.
4. Commit the folder the way the project commits documentation (its own rules on authorship and messages apply).
5. Offer the `CLAUDE.md` block in `claude-md-snippet.md` if the project does not have it, so updates happen without being asked.
