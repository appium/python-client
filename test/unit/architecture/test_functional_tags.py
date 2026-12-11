"""Guardrail: every functional (e2e) test is tagged `functional` plus `green_path` or `client_owned`, with a one-line reason."""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FILES = sorted(
    {
        *ROOT.glob('drivers/*/tests/functional/*_test.py'),
        *ROOT.glob('plugins/*/tests/functional/*_test.py'),
        *ROOT.glob('test/functional/*_test.py'),
    }
)
KIND = {'green_path', 'client_owned'}


def _marks(nodes) -> set[str]:
    """Names of `pytest.mark.<name>` used as a decorator or as a (list of) module-level `pytestmark` value"""
    found = set()
    for node in nodes:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Attribute) and sub.value.attr == 'mark':
                found.add(sub.attr)
    return found


def _tests(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith('test'):
            yield node
        elif isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
            yield from (m for m in node.body if isinstance(m, ast.FunctionDef) and m.name.startswith('test'))


def test_functional_files_exist():
    assert FILES


@pytest.mark.parametrize('path', FILES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_every_functional_test_has_its_tags_and_a_reason(path):
    source = path.read_text(encoding='utf-8')
    tree = ast.parse(source)
    module_marks = _marks(
        n.value for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'pytestmark' for t in n.targets)
    )
    classes = {n.name: _marks(n.decorator_list) for n in tree.body if isinstance(n, ast.ClassDef)}
    problems = []
    for test in _tests(tree):
        marks = module_marks | _marks(test.decorator_list) | set().union(*classes.values())
        if 'functional' not in marks:
            problems.append(f'{test.name}: missing the `functional` marker')
        if not marks & KIND:
            problems.append(f'{test.name}: needs `green_path` or `client_owned`')
    assert not problems, problems
    assert source.count('# reason:') >= 1, 'a one-line `# reason:` comment must say why the test is functional'
