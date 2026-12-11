#!/usr/bin/env python
"""Checks the docs pages: no new multi-line inline Python blocks, no hardcoded current version, a compatibility table that matches
pyproject.toml.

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
# The current version is not typed into the pages: a pin such as `>=7.0.0b0,<8` or a prerelease such as `7.0.0b1` goes stale with the next
# release. Only the history tables are about versions.
HISTORY_PAGES = {'docs/compatibility.md', 'docs/migration/older.md'}
HARDCODED_VERSION = re.compile(r'>=\s*\d+\.\d+(\.\d+)?(b\d+)?\s*,\s*<\s*\d+|(?<![\d.])\d+\.\d+\.\d+(b\d+|-beta\b)')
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


def compatibility_problems() -> list[str]:
    """The first row of the compatibility table (the current client) has the Selenium and Python minimums of pyproject.toml."""
    pyproject = (ROOT / 'pyproject.toml').read_text(encoding='utf-8')  # no TOML parser in the standard library before 3.11
    selenium_match = re.search(r'"selenium>=([\d.]+)', pyproject)
    python_match = re.search(r'^requires-python = ">=([\d.]+)"', pyproject, flags=re.MULTILINE)
    if selenium_match is None or python_match is None:
        return ['pyproject.toml: no selenium minimum or requires-python found']
    selenium, python = selenium_match.group(1), python_match.group(1)
    rows = [line for line in (DOCS / 'compatibility.md').read_text(encoding='utf-8').splitlines() if line.startswith('| `')]
    cells = [cell.strip() for cell in rows[0].strip('|').split('|')]
    expected = (f'`{selenium}`+', f'{python}+')
    if (cells[1], cells[2]) != expected:
        return [
            f'docs/compatibility.md: the first row has Selenium {cells[1]} and Python {cells[2]}, pyproject.toml has {expected}'
        ]
    return []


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
        if name not in HISTORY_PAGES and (version := HARDCODED_VERSION.search(text)):
            problems.append(
                f'{name}: hardcoded version "{version.group(0)}": say it without a number, or link to the compatibility page'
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
