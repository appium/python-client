#!/usr/bin/env python
"""Fails when a docs page has a new multi-line Python code block.

Longer examples live in docs-snippets/ (checked by ruff and mypy) and are included with `--8<-- "file.py:section"`. A page may keep a
block of up to MAX_LINES lines inline. Pages that still have longer ones are listed in script/docs-legacy-inline-code.txt, which may
only shrink: an entry that no longer has a long block fails the check too.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
LEGACY = ROOT / 'script' / 'docs-legacy-inline-code.txt'
MAX_LINES = 3
FENCE = re.compile(r'^\s*```(\w*)\s*$')


def long_python_blocks(text: str) -> list[tuple[int, int]]:
    """(first line, number of lines) of every fenced Python block longer than MAX_LINES."""
    lines = text.splitlines()
    found = []
    i = 0
    while i < len(lines):
        match = FENCE.match(lines[i])
        if match and match.group(1) == 'python':
            end = i + 1
            while end < len(lines) and not FENCE.match(lines[end]):
                end += 1
            length = end - i - 1
            if length > MAX_LINES and not any('--8<--' in line for line in lines[i + 1 : end]):
                found.append((i + 1, length))
            i = end
        i += 1
    return found


def legacy_pages() -> set[str]:
    return {line.strip() for line in LEGACY.read_text().splitlines() if line.strip() and not line.startswith('#')}


MANGLED = re.compile(r'--8\s+<|--8<\s+--')  # what ruff format makes of a snippet include


def check() -> list[str]:
    problems = []
    legacy = legacy_pages()
    for page in sorted(DOCS.rglob('*.md')):
        name = page.relative_to(ROOT).as_posix()
        text = page.read_text(encoding='utf-8')
        if MANGLED.search(text):
            problems.append(
                f'{name}: a snippet include was rewritten by a formatter (--8 < --): it must be --8<-- "file.py:section"'
            )
        blocks = long_python_blocks(text)
        if blocks and name not in legacy:
            where = ', '.join(f'line {line} ({length} lines)' for line, length in blocks)
            problems.append(f'{name}: inline Python block longer than {MAX_LINES} lines at {where}: move it to docs-snippets/')
        if not blocks and name in legacy:
            problems.append(f'{name}: no long inline block left, remove it from {LEGACY.relative_to(ROOT)}')
    problems.extend(
        f'{name}: listed in {LEGACY.name} but there is no such page' for name in sorted(legacy) if not (ROOT / name).exists()
    )
    return problems


if __name__ == '__main__':
    found = check()
    print('\n'.join(found))
    sys.exit(1 if found else 0)
