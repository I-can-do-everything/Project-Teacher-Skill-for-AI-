"""Find where a project's teaching chapters (docs/learn) cover something, so only that part is read.

Teaching chapters are long. Instead of reading a whole chapter, run this script to get the
chapter, the section heading and the exact line range, then read just those lines.

Usage:

    python find.py CON-012                  every section that mentions an ID
    python find.py "job queue"              case insensitive text search
    python find.py --toc                    every chapter's sections with line ranges
    python find.py --toc 04                 one chapter's sections
    python find.py --cites src/api/app.py   sections that cite a file (use after the code changes)
    python find.py --quiz 04                that chapter's questions, without the answers
    python find.py --answer 04 2            the answer to question 2 only
    python find.py --answers 04             every question with its answer

Where the chapters are looked for, in order:
    --dir PATH, then the LEARN_DIR environment variable, then docs/learn in the current
    folder or the nearest parent folder that has one.

Only the Python standard library is used.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import os


def locate(explicit: str | None) -> Path:
    """The teaching folder: --dir, then LEARN_DIR, then docs/learn here or in a parent folder."""
    if explicit:
        return Path(explicit).expanduser()
    if os.environ.get("LEARN_DIR"):
        return Path(os.environ["LEARN_DIR"]).expanduser()
    here = Path.cwd().resolve()
    for folder in (here, *here.parents):
        if (folder / "docs" / "learn").is_dir():
            return folder / "docs" / "learn"
    raise SystemExit("No docs/learn folder found here or above. Pass --dir PATH.")


def chapters(folder: Path) -> list[Path]:
    """Chapter files in reading order (01, 02, ...), then the README."""
    files = sorted(folder.glob("[0-9][0-9]-*.md"))
    readme = folder / "README.md"
    return files + ([readme] if readme.exists() else [])


def sections(path: Path) -> list[tuple[str, int, int]]:
    """Each '## ' or '### ' heading with its first and last line (1 based, inclusive).

    A '##' section runs until the next '##'; a '###' section until the next '##' or '###'.
    Headings inside fenced code blocks are ignored.
    """
    lines = path.read_text(encoding="utf-8").split("\n")
    heads: list[tuple[int, int, str]] = []  # (line number, level, title)
    in_code = False
    for n, line in enumerate(lines, start=1):
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and (m := re.match(r"(#{2,3}) (.+)", line)):
            heads.append((n, len(m.group(1)), m.group(2).strip()))
    out = []
    for i, (n, level, title) in enumerate(heads):
        end = len(lines)
        for n2, level2, _ in heads[i + 1:]:
            if level2 <= level:
                end = n2 - 1
                break
        out.append((("  " if level == 3 else "") + title, n, end))
    return out


def pick(folder: Path, prefix: str) -> Path:
    match = [p for p in chapters(folder) if p.name.startswith(prefix.zfill(2))]
    if not match:
        raise SystemExit(f"No chapter starts with {prefix!r} in {folder}")
    return match[0]


def toc(folder: Path, prefix: str | None) -> None:
    files = [pick(folder, prefix)] if prefix else chapters(folder)
    for f in files:
        print(f"\n{f.name}")
        for title, start, end in sections(f):
            print(f"  lines {start}-{end}: {title}")


def numbered(text: str) -> list[str]:
    """Split '1. ...' / '2. ...' list items, keeping each item's continuation lines."""
    items: list[str] = []
    for line in text.strip().split("\n"):
        if m := re.match(r"\d+\.\s+(.*)", line):
            items.append(m.group(1))
        elif items and line.strip():
            items[-1] += "\n" + line.strip()
    return items


def plain(html_text: str) -> str:
    return re.sub(r"</?code>", "`", html_text).strip()


def quiz_items(path: Path) -> list[tuple[str, str]]:
    """The chapter's questions and answers, whichever of the two layouts the chapter uses.

    Layout 1: a numbered list of questions, then one <details> block with numbered answers.
    Layout 2: one <details> per question, the question in <summary> and the answer in the body.
    """
    text = path.read_text(encoding="utf-8")
    if "## Check your understanding" not in text:
        return []
    body = text.split("## Check your understanding", 1)[1]
    blocks = re.findall(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", body, re.S)
    if len(blocks) == 1 and blocks[0][0].strip().lower() == "answers":
        questions = numbered(body.split("<details>", 1)[0])
        answers = numbered(blocks[0][1])
        return list(zip(questions, answers + [""] * (len(questions) - len(answers))))
    return [(re.sub(r"^\d+\.\s*", "", plain(q)), a.strip()) for q, a in blocks]


def quiz(folder: Path, prefix: str, mode: str, number: int | None = None) -> None:
    path = pick(folder, prefix)
    items = quiz_items(path)
    if not items:
        raise SystemExit(f"{path.name} has no 'Check your understanding' questions.")
    if number is not None:
        if not 1 <= number <= len(items):
            raise SystemExit(f"{path.name} has questions 1 to {len(items)}.")
        q, a = items[number - 1]
        print(f"{number}. {q}" if mode == "question" else f"{number}. {a}")
        return
    for i, (q, a) in enumerate(items, start=1):
        print(f"{i}. {q}" if mode == "question" else f"{i}. {q}\n   Answer: {a}")
        print()


LISTS = ("Concepts covered", "Bugs covered", "Check your understanding")


def regions(path: Path) -> list[tuple[str, int, int]]:
    """The smallest sections that hold text: each '###' subsection, and the part of each '##'
    section before its first subsection. Matches are reported against these, so a hit inside
    "4.2 How it works" points at 4.2, not at the whole of section 4."""
    out = []
    secs = sections(path)
    for i, (title, start, end) in enumerate(secs):
        if title.startswith("  "):
            out.append((title.strip(), start, end))
            continue
        child = next((s for s in secs[i + 1:] if s[0].startswith("  ") and start < s[1] <= end), None)
        out.append((title, start, child[1] - 1 if child else end))
    return out


def report(folder: Path, pattern: re.Pattern, weak: re.Pattern | None = None) -> int:
    """Print matching regions, main text first. Concept tables and quizzes are listed on one line
    at the end, because they only repeat what the main text teaches (but quiz answers may need
    updating too). With `weak`, regions matching only the weak pattern are listed separately."""
    strong_hits, weak_hits, listed = [], [], []
    for f in chapters(folder):
        lines = f.read_text(encoding="utf-8").split("\n")
        for title, start, end in regions(f):
            text = lines[start - 1:end]
            hits = sum(len(pattern.findall(line)) for line in text)
            entry = f"{f.name}  lines {start}-{end}  ({hits}x)  {title}"
            if hits and title in LISTS:
                listed.append(f"{f.name[:2]} {title.lower()}")
            elif hits:
                strong_hits.append(entry)
            elif weak and (w := sum(len(weak.findall(line)) for line in text)):
                weak_hits.append(f"{f.name}  lines {start}-{end}  ({w}x)  {title}")
    for line in strong_hits:
        print(line)
    if weak_hits:
        print("\nMention only the file name (check if they mean this file):")
        for line in weak_hits:
            print("  " + line)
    if listed:
        print("\nAlso listed in: " + ", ".join(listed))
    return len(strong_hits) + len(weak_hits) + len(listed)


def search(folder: Path, term: str) -> None:
    """Print every section that mentions the term, with how many times it does."""
    is_id = re.fullmatch(r"[A-Z]{2,4}-\d{2,3}", term) is not None
    pattern = re.compile(rf"\b{re.escape(term)}\b" if is_id else re.escape(term), 0 if is_id else re.I)
    if not report(folder, pattern):
        print(f"No section mentions {term!r}. Try a shorter phrase, or check the concept index chapter.")


def cites(folder: Path, path: str) -> None:
    """Sections that cite a file. Chapters often shorten paths (`api/app.py` for
    `backend/src/app/api/app.py`), so any trailing part of two or more segments counts as a
    citation; the bare file name alone is reported separately, as it may mean another file."""
    parts = path.strip("/").split("/")
    keys = sorted({"/".join(parts[i:]) for i in range(len(parts) - 1)}, key=len, reverse=True)
    def compile_(ks: list[str]) -> re.Pattern:
        return re.compile("|".join(rf"(?<![\w/.]){re.escape(k)}\b" for k in ks))
    strong = compile_(keys) if keys else compile_([parts[-1]])
    weak = compile_([parts[-1]]) if keys else None
    if not report(folder, strong, weak):
        print(f"No chapter cites {path}. If it holds something worth teaching, a section may be missing.")


def main(argv: list[str]) -> None:
    explicit = None
    if "--dir" in argv:
        i = argv.index("--dir")
        explicit = argv[i + 1]
        del argv[i:i + 2]
    if not argv:
        print(__doc__)
        return
    folder = locate(explicit)
    if argv[0] == "--cites":
        cites(folder, argv[1])
    elif argv[0] == "--toc":
        toc(folder, argv[1] if len(argv) > 1 else None)
    elif argv[0] == "--quiz":
        quiz(folder, argv[1], "question")
    elif argv[0] == "--answers":
        quiz(folder, argv[1], "answer")
    elif argv[0] == "--answer":
        quiz(folder, argv[1], "answer", int(argv[2]))
    else:
        search(folder, " ".join(argv))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except BrokenPipeError:  # output piped into head or similar; nothing to report
        pass
