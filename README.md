# Project Teacher

A skill for AI coding assistants with one goal: when your project is finished, you completely understand what you built.

It writes a teaching folder (`docs/learn`) from your project's actual code, keeps it up to date after changes, and teaches you from it.

## What you get

- Chapters on the problem, the data, the architecture, the tools and why they were chosen
- Every bug told as a story: how it was found, how it was fixed and how the fix was proved
- A quiz at the end of each chapter
- A check that warns you when code quoted in a chapter no longer matches the file

## Install

For Claude Code, copy the `project-teacher` folder into `~/.claude/skills/`, then ask it to build a teaching folder for your project.

The two scripts need only Python 3 and its standard library.

## Feedback

Try it on something you built and open an issue with what it got wrong or what it left you unable to answer.

## Licence

MIT. See [LICENSE](LICENSE).
