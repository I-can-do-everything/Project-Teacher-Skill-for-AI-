"""Check a project's teaching folder (docs/learn) for the problems that make teaching material untrustworthy.

Usage:

    python check.py                  check docs/learn found from the current folder
    python check.py --dir PATH       check another folder
    python check.py --allow-dashes   do not report em and en dashes

Errors (exit code 1) are broken structure: a chapter without its title, its "What you will learn"
list or its quiz, a quiz whose answers cannot be matched to its questions, a README that does not
list every chapter, a missing "verified against" stamp, or a relative link to a file that does not
exist.

Warnings (exit code 0) need a human look: a code excerpt that no longer matches the file cited just
above it, a code path the chapter cites that is not in the repository (renamed, deleted, or a
shortened path that matches nothing), a link to a heading that
does not exist, a CON id used in a chapter but missing from the concept index, and em or en dashes.

Code paths are checked when written in backticks with at least one folder and a code file at the end
(`src/api/app.py`, also `src/api/app.py:create_app`). Bare file names and folders are not checked.

Only the Python standard library is used. The repository is the one around the current folder (or,
failing that, around the teaching folder), found with `git rev-parse`.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # do not leave a __pycache__ inside the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
from find import chapters, locate, quiz_items  # noqa: E402

CODE_SUFFIXES = (
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".sql", ".yaml", ".yml", ".toml", ".json",
    ".css", ".scss", ".html", ".go", ".rs", ".java", ".kt", ".rb", ".php", ".cs", ".swift", ".sh",
    ".typ", ".vue", ".svelte", ".c", ".h", ".cpp", ".dart", ".ex", ".lock", ".cfg", ".ini",
)
STAMP = re.compile(r"<!--\s*learn:\s*verified-commit=(\w+)\s+date=(\d{4}-\d{2}-\d{2})\s*-->")


def repo_files(start: Path) -> tuple[Path | None, list[str]]:
    try:
        root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=start, capture_output=True,
                              text=True, check=True).stdout.strip()
        files = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True,
                               check=True).stdout.split("\n")
        return Path(root), [f for f in files if f]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None, []


def ignored(root: Path | None, path: str) -> bool:
    """True if git ignores the path (generated output such as dist/ or caches), so it is not expected."""
    if root is None:
        return False
    return subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=root).returncode == 0


def slug(heading: str) -> str:
    """GitHub's heading anchor: lower case, punctuation removed, spaces become hyphens."""
    h = re.sub(r"<[^>]+>", "", heading).strip().lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def anchors(path: Path) -> set[str]:
    seen: dict[str, int] = {}
    out = set()
    in_code = False
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and (m := re.match(r"#{1,6} (.+)", line)):
            s = slug(m.group(1))
            n = seen.get(s, 0)
            out.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
    return out


def prose(text: str) -> str:
    """The text with fenced code blocks blanked, so code samples are not checked as prose."""
    out, in_code = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            in_code = not in_code
            out.append("")
        else:
            out.append("" if in_code else line)
    return "\n".join(out)


ELLIPSIS = re.compile(r"^\s*(#|//|--|/\*|\*|<!--)?\s*(\.\.\.|\u2026)\s*(-->|\*/)?\s*$")


def stale_excerpts(f: Path, raw: str, root: Path, tracked: list[str]) -> list[str]:
    """Code excerpts that no longer match the file they say they come from.

    A fenced block counts as an excerpt when the non empty line directly above it cites a file in
    backticks (the label line the writing guide asks for, such as "`src/api/app.py`, function
    `create_app`:"). Every line of the block, ignoring indentation, blank lines and lines shortened
    with "...", must appear in that file as it is now. If the label cites several files, matching
    any one of them is enough. Blocks with no cited file above them
    (diagrams, commands, examples) are not checked.
    """
    out = []
    lines = raw.split("\n")
    i = 0
    while i < len(lines):
        if not lines[i].startswith("```") or lines[i].strip() in ("```mermaid",):
            i += 1
            continue
        start = i
        j = i + 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        block = lines[start + 1:j]
        above = [x for x in lines[max(0, start - 6):start] if x.strip()][-1:]
        cited = re.findall(r"`([\w@.\-]+(?:/[\w@.\-]+)+)(?:[:#][^`]*)?`", " ".join(above))
        results = []
        for path in cited:
            clean = path.removeprefix("./")
            match = [t for t in tracked if t == clean or t.endswith("/" + clean)]
            if len(match) != 1 or not (root / match[0]).is_file():
                continue
            have = {x.strip() for x in (root / match[0]).read_text(encoding="utf-8", errors="replace").split("\n")}
            want = [x.strip() for x in block if x.strip() and not ELLIPSIS.match(x) and "..." not in x and "\u2026" not in x]
            if want:
                results.append((path, want, [x for x in want if x not in have]))
        if results and all(missing for _, _, missing in results):
            path, want, missing = min(results, key=lambda r: len(r[2]))
            out.append(f"{f.name}:{start + 1}: excerpt of `{path}` no longer matches the file "
                       f"({len(missing)} of {len(want)} lines not found, first: {missing[0][:60]!r}).")
        i = j + 1
    return out


def main(argv: list[str]) -> int:
    explicit = argv[argv.index("--dir") + 1] if "--dir" in argv else None
    allow_dashes = "--allow-dashes" in argv
    folder = locate(explicit)
    errors: list[str] = []
    warnings: list[str] = []
    files = [f for f in chapters(folder) if f.name != "README.md"]
    root, tracked = repo_files(Path.cwd())
    if root is None:
        root, tracked = repo_files(folder)

    readme = folder / "README.md"
    if not readme.exists():
        errors.append("README.md is missing (it holds the reading order and the verified stamp).")
    else:
        text = readme.read_text(encoding="utf-8")
        for f in files:
            if f"({f.name}" not in text:
                errors.append(f"README.md does not link {f.name} in its reading order.")
        if not STAMP.search(text):
            errors.append("README.md has no stamp like <!-- learn: verified-commit=abc1234 date=2026-01-31 -->.")

    def is_index_file(f: Path) -> bool:
        title = f.read_text(encoding="utf-8").split("\n", 1)[0].lower()
        return bool(re.search(r"index|glossary|concepts", f.name + " " + title))

    index = next((f for f in files if is_index_file(f)), None)
    index_ids = set(re.findall(r"\bCON-\d+\b", index.read_text(encoding="utf-8"))) if index else set()

    for f in files:
        raw = f.read_text(encoding="utf-8")
        text = prose(raw)
        is_index = f is index
        if not re.match(rf"# {re.escape(f.name[:2])}\. \S", raw):
            errors.append(f"{f.name}: first line should be '# {f.name[:2]}. Title'.")
        if not is_index and "What you will learn" not in raw:
            errors.append(f"{f.name}: no 'What you will learn' list near the top.")
        if not is_index:
            items = quiz_items(f)
            if len(items) < 3:
                errors.append(f"{f.name}: 'Check your understanding' has {len(items)} questions (need 3 or more).")
            elif not all(a.strip() for _, a in items):
                errors.append(f"{f.name}: some quiz questions have no answer, or answers are not numbered to match.")

        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"[a-z]+:", target):
                continue  # web links are not checked
            file_part, _, anchor = target.partition("#")
            dest = (f.parent / file_part).resolve() if file_part else f
            if not dest.exists():
                errors.append(f"{f.name}: link to {target} points at a missing file.")
            elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                warnings.append(f"{f.name}: link {target} names a heading that does not exist.")

        if tracked:
            for path in sorted(set(re.findall(r"`([\w@.\-]+(?:/[\w@.\-]+)+)(?:[:#][^`]*)?`", text))):
                # Only real file paths: at least one folder, a code file at the end. Bare file names,
                # folders and web routes (starting with "/") are too ambiguous to check.
                clean = path.removeprefix("./")
                if path.startswith("/") or not clean.endswith(CODE_SUFFIXES):
                    continue
                if any(t == clean or t.endswith("/" + clean) for t in tracked) or ignored(root, clean):
                    continue
                warnings.append(f"{f.name}: cites `{path}`, which matches no file in the repository "
                                "(renamed or deleted? fine if the chapter describes old code on purpose).")

        if tracked and root is not None:
            warnings += stale_excerpts(f, raw, root, tracked)

        if index and not is_index:
            for cid in sorted(set(re.findall(r"\bCON-\d+\b", text)) - index_ids):
                warnings.append(f"{f.name}: uses {cid}, which is not in {index.name}.")

        if not allow_dashes:
            for n, line in enumerate(raw.split("\n"), start=1):
                if "\u2013" in line or "\u2014" in line:
                    warnings.append(f"{f.name}:{n}: em or en dash.")

    if root is None:
        warnings.append("Not inside a git repository, so cited code paths were not checked.")
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("warning", w)
    print(f"\n{len(files)} chapters checked in {folder}: {len(errors)} errors, {len(warnings)} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
