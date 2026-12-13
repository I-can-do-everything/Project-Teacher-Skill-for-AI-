# Making the teaching automatic in a project

Skills are used when a task matches them. To make sure the teaching folder is kept up to date after every change, without being asked, the project's `CLAUDE.md` should say so. Offer the owner this block (they paste it; do not edit their `CLAUDE.md` without permission):

```markdown
## Teaching folder

The goal is that I completely understand this system. Use the project-teacher skill:

- If `docs/learn/` does not exist, offer to build it when a milestone is reached.
- At the end of every task that changes how the system works (a feature, a fix, a design or stack
  change), update the affected chapters of `docs/learn/`, add new bugs to the bug chapter as stories
  and new concepts to the concept index, run the skill's `check.py`, update the verified stamp, and
  tell me which chapters changed.
- When I ask how or why something works, teach it from `docs/learn/` and check it against the code.
```

Once pasted, the skill's "Updating after a change" steps run at the end of each task.
