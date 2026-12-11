"""Guardrail: core sources must not use platform vocabulary (see the modular architecture plan).

Existing offenders are listed in vocabulary_baseline.txt and the list may only shrink.
Regenerate with: UPDATE_BASELINE=1 pytest test/unit/architecture
"""

import ast
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASELINE = Path(__file__).with_name('vocabulary_baseline.txt')

# Core scope: everything except driver-specific packages (shrinks as modules move out in Phase 1)
CORE = [
    'appium/common',
    'appium/_internal',
    'appium/options/common',
    'appium/protocols',
    'appium/webdriver/common',
    'appium/webdriver/webdriver.py',
    'appium/webdriver/webelement.py',
    'appium/webdriver/appium_connection.py',
    'appium/webdriver/appium_service.py',
    'appium/webdriver/client_config.py',
    'appium/webdriver/errorhandler.py',
    'appium/webdriver/switch_to.py',
    'appium/webdriver/locator_converter.py',
    'appium/webdriver/appium_command.py',
]
STRONG = re.compile(r'android|xcuit|uiautomator|espresso|flutter|wincore|mac2|safari|gecko|chromium', re.IGNORECASE)
WEAK = re.compile(r'(?<![A-Za-z])(?:ios|IOS|iOS)(?![a-z])|(?<![a-z])windows', re.IGNORECASE)


def _hit(text: str) -> bool:
    return bool(STRONG.search(text) or WEAK.search(text))


def _files():
    for entry in CORE:
        path = ROOT / entry
        yield from sorted(path.rglob('*.py')) if path.is_dir() else [path]


def _docstring_nodes(tree: ast.AST) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                ids.add(id(body[0].value))
    return ids


def _offenders(path: Path) -> set[str]:
    rel = path.relative_to(ROOT).as_posix()
    tree = ast.parse(path.read_text(encoding='utf-8'))
    docs = _docstring_nodes(tree)
    found: set[str] = set()
    for node in ast.walk(tree):
        names: list[tuple[str, str]] = []
        if isinstance(node, ast.ImportFrom):
            names.append(('import', node.module or ''))
            names += [('import', a.name) for a in node.names]
        elif isinstance(node, ast.Import):
            names += [('import', a.name) for a in node.names]
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(('name', node.name))
        elif isinstance(node, ast.arg):
            names.append(('name', node.arg))
        elif isinstance(node, ast.Name):
            names.append(('name', node.id))
        elif isinstance(node, ast.Attribute):
            names.append(('name', node.attr))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            names.append(('str', node.value))
        for kind, text in names:
            if _hit(text):
                found.add(f'{rel}:{kind}:{text.strip()[:80]!r}')
    return found


def test_core_has_no_new_platform_vocabulary():
    current: set[str] = set()
    for path in _files():
        current |= _offenders(path)
    if os.environ.get('UPDATE_BASELINE'):
        BASELINE.write_text(''.join(f'{line}\n' for line in sorted(current)), encoding='utf-8')
    baseline = set(BASELINE.read_text(encoding='utf-8').splitlines()) if BASELINE.exists() else set()
    new = sorted(current - baseline)
    assert not new, 'new platform vocabulary in core:\n' + '\n'.join(new)
    stale = sorted(baseline - current)
    assert not stale, 'baseline entries no longer needed (remove them):\n' + '\n'.join(stale)
