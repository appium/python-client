"""Guardrail: public modules define `__all__`, and every core module is classified (docs/extending/public-modules.md)."""

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
PAGE = ROOT / 'docs' / 'extending' / 'public-modules.md'
CORE_ROOT = ROOT / 'src'
# Source roots of the workspace members, each holding a portion of the `appium` namespace
SOURCE_ROOTS = [CORE_ROOT, *sorted(ROOT.glob('drivers/*/src')), *sorted(ROOT.glob('plugins/*/src'))]
EXTENSION_PACKAGES = ('drivers', 'plugins')


def _listed(section: str) -> set[str]:
    text = PAGE.read_text(encoding='utf-8')
    body = text.split(f'## {section}\n', 1)[1].split('\n## ', 1)[0]
    return set(re.findall(r'^- `(appium[\w.]*)`', body, flags=re.MULTILINE))


def _module_name(path: Path) -> str:
    source_root = next(r for r in SOURCE_ROOTS if path.is_relative_to(r))
    parts = path.relative_to(source_root).with_suffix('').parts
    return '.'.join(parts[:-1] if parts[-1] == '__init__' else parts)


def _is_package_marker(tree: ast.Module) -> bool:
    """An empty module or one with only a docstring."""
    return all(isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) for n in tree.body)


def _files(core: bool):
    for path in sorted(p for root in SOURCE_ROOTS for p in (root / 'appium').rglob('*.py')):
        in_extension = (
            path.relative_to(next(r for r in SOURCE_ROOTS if path.is_relative_to(r)) / 'appium').parts[0] in EXTENSION_PACKAGES
        )
        if in_extension == core or '__pycache__' in path.parts:
            continue
        if _is_package_marker(ast.parse(path.read_text(encoding='utf-8'))):
            continue
        yield path


def _bound_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names.update((a.asname or a.name).split('.')[0] for a in node.names)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.add(node.id)
    return names


def _all_names(tree: ast.Module) -> list[str] | None:
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '__all__' for t in node.targets):
            return [ast.literal_eval(e) for e in node.value.elts]  # type: ignore[attr-defined]
    return None


def test_every_core_module_is_classified():
    public, private = _listed('Public core modules'), _listed('Private core modules')
    core = {_module_name(p) for p in _files(core=True)}

    assert not public & private
    assert core == public | private, (
        f'unclassified: {sorted(core - public - private)}; listed but missing: {sorted((public | private) - core)}'
    )


def _public_files():
    private = _listed('Private core modules')
    core = [p for p in _files(core=True) if _module_name(p) not in private]
    return [*core, *_files(core=False)]


@pytest.mark.parametrize('path', _public_files(), ids=_module_name)
def test_public_module_defines_a_valid_all(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    names = _all_names(tree)

    assert names is not None, f'{_module_name(path)} has no __all__'
    assert len(names) == len(set(names)), 'duplicates in __all__'
    assert set(names) <= _bound_names(tree), f'__all__ names that do not exist: {sorted(set(names) - _bound_names(tree))}'
    assert names == sorted(names), '__all__ is not sorted'
