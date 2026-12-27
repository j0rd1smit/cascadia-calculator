"""Check .notes: wikilinks resolve, backticked repo paths exist, index.md lists every note once."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / ".notes"
META = {NOTES / "CLAUDE.md", NOTES / "index.md"}
PATH_PREFIXES = ("training/", "frontend/", "design/", "scripts/", ".notes/")


def main() -> int:
    notes = {path for path in NOTES.rglob("*.md") if path not in META}
    names = {path.stem for path in notes}
    errors = []

    for path in sorted([*notes, *META, ROOT / "CLAUDE.md", *(ROOT / "design").glob("*.md")]):
        text = path.read_text()
        where = path.relative_to(ROOT)
        if path != NOTES / "CLAUDE.md":
            errors += [f"{where}: no note named [[{n}]]" for n in re.findall(r"\[\[([^\]]+)\]\]", text) if n not in names]
        for ref in re.findall(r"`([^`\s*<>]+)`", text):
            if ref.startswith(PATH_PREFIXES) and not (ROOT / ref).exists() and not is_git_ignored(ref):
                errors.append(f"{where}: path does not exist: {ref}")

    listed = re.findall(r"^(\.notes/\S+\.md): \S", (NOTES / "index.md").read_text(), flags=re.MULTILINE)
    expected = {str(path.relative_to(ROOT)) for path in notes}
    errors += [f"index.md: missing {path}" for path in sorted(expected - set(listed))]
    errors += [f"index.md: no such note {path}" for path in sorted(set(listed) - expected)]
    errors += [f"index.md: listed twice {path}" for path in sorted({p for p in listed if listed.count(p) > 1})]

    print("\n".join(errors) if errors else f"{len(notes)} notes ok")
    return 1 if errors else 0


def is_git_ignored(ref: str) -> bool:
    return subprocess.run(["git", "check-ignore", "-q", ref], cwd=ROOT, check=False).returncode == 0


if __name__ == "__main__":
    sys.exit(main())
