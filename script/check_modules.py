"""Fail when a drivers/* or plugins/* module drifts from script/module-template.

`--list` prints the module directories as JSON (CI matrix).

The template placeholders are {slug} (e.g. mac2-driver), {description}, {version} and {dependencies}.
"""

import json
import re
import sys
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / 'script' / 'module-template' / 'pyproject.toml.tmpl').read_text()
# Module-specific fields; everything else must equal the template.
KIND = {'drivers': 'driver', 'plugins': 'plugin'}


def slug_of(module_dir: Path) -> str:
    return f'{module_dir.name.replace("_", "-")}-{KIND[module_dir.parent.name]}'


def render(module_dir: Path, project: dict) -> dict:
    return tomllib.loads(
        TEMPLATE.format(
            slug=slug_of(module_dir),
            description=json.dumps(project['description']),
            version=json.dumps(project['version']),
            dependencies=json.dumps(project['dependencies']),
        )
    )


def modules() -> list[Path]:
    return sorted(p.parent for kind in KIND for p in (ROOT / kind).glob('*/pyproject.toml'))


def check(module_dir: Path) -> list[str]:
    rel = module_dir.relative_to(ROOT)
    errors = []
    actual = tomllib.loads((module_dir / 'pyproject.toml').read_text())
    project = actual.get('project', {})
    if missing := {'description', 'version', 'dependencies'} - project.keys():
        return [f'{rel}: [project] lacks {sorted(missing)}']
    if actual != render(module_dir, project):
        errors.append(f'{rel}/pyproject.toml differs from script/module-template/pyproject.toml.tmpl')
    core_dep = any(d.replace(' ', '').lower().startswith('appium-python-client>=') for d in project['dependencies'])
    if not core_dep:
        errors.append(f'{rel}: dependencies must pin appium-python-client')
    if (module_dir / 'LICENSE').read_bytes() != (ROOT / 'LICENSE').read_bytes():
        errors.append(f'{rel}/LICENSE must be a copy of the root LICENSE')
    if not (module_dir / 'README.md').is_file():
        errors.append(f'{rel}/README.md is missing')
    package = module_dir / 'src' / 'appium' / module_dir.parent.name / module_dir.name
    if not (package / '__init__.py').is_file():
        errors.append(f'{rel}: expected package {package.relative_to(module_dir)}')
    if not (package / 'py.typed').is_file():
        errors.append(f'{package.relative_to(ROOT)}/py.typed is missing')
    namespaces = (module_dir / 'src' / 'appium', module_dir / 'src' / 'appium' / module_dir.parent.name)
    errors += [
        f'{n.relative_to(ROOT)}/__init__.py must not exist (namespace package)'
        for n in namespaces
        if (n / '__init__.py').exists()
    ]
    return errors


def check_root(members: list[Path]) -> list[str]:
    root = tomllib.loads((ROOT / 'pyproject.toml').read_text())
    errors = []
    mypy_path = {p.removeprefix('$MYPY_CONFIG_FILE_DIR/') for p in root['tool']['mypy']['mypy_path']}
    modules = set(root['dependency-groups']['modules'])
    sources = root['tool']['uv']['sources']
    extras = root['project']['optional-dependencies']
    all_extra = {re.split(r'[<>=!~ ]', d, maxsplit=1)[0] for d in extras.get('all', [])}
    for m in members:
        rel = m.relative_to(ROOT).as_posix()
        name = f'appium-python-client-{slug_of(m)}'
        if f'{rel}/src' not in mypy_path:
            errors.append(f'pyproject.toml: [tool.mypy] mypy_path lacks {rel}/src')
        if name not in modules or sources.get(name) != {'workspace': True}:
            errors.append(f'pyproject.toml: modules group and [tool.uv.sources] must list {name}')
        extra = m.name.replace('_', '-')
        if [re.split(r'[<>=!~ ]', d, maxsplit=1)[0] for d in extras.get(extra, [])] != [name]:
            errors.append(f'pyproject.toml: [project.optional-dependencies] {extra} must be exactly {name}')
        if name not in all_extra:
            errors.append(f'pyproject.toml: the `all` extra must list {name}')
    return errors


def main() -> int:
    members = modules()
    if '--list' in sys.argv:
        print(json.dumps([m.relative_to(ROOT).as_posix() for m in members]))
        return 0
    errors = [e for m in members for e in check(m)] + check_root(members)
    print('\n'.join(errors) or f'{len(members)} modules match the template')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
