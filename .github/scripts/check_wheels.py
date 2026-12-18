"""Check built wheels: no file shipped twice, then (--import) import every module in them.

Usage: python .github/scripts/check_wheels.py WHEEL_DIR [--import]
`--import` runs inside a venv holding all the wheels (install smoke test).
"""

import collections
import importlib
import sys
import zipfile
from pathlib import Path


def _is_private(archive: zipfile.ZipFile) -> bool:
    """Workspace-only distributions (testkit, examples) are never published nor installed with the others."""
    metadata = next(n for n in archive.namelist() if n.endswith('.dist-info/METADATA'))
    return 'Classifier: Private :: Do Not Upload' in archive.read(metadata).decode('utf-8')


def wheel_files(wheel_dir: Path) -> dict[str, list[str]]:
    owners: dict[str, list[str]] = collections.defaultdict(list)
    for wheel in sorted(wheel_dir.glob('*.whl')):
        with zipfile.ZipFile(wheel) as archive:
            if _is_private(archive):
                continue
            for name in archive.namelist():
                if '.dist-info/' not in name and not name.endswith('/'):
                    owners[name].append(wheel.name)
    return owners


def _try_import(module: str) -> str | None:
    try:
        importlib.import_module(module)
    except Exception as e:  # noqa: BLE001
        return f'import {module}: {e!r}'
    return None


def main(wheel_dir: Path, import_all: bool) -> int:
    owners = wheel_files(wheel_dir)
    errors = [f'{name} is in {", ".join(w)}' for name, w in sorted(owners.items()) if len(w) > 1]
    namespaces = {'appium/__init__.py', 'appium/drivers/__init__.py', 'appium/plugins/__init__.py'}
    errors += [
        f'{name} must not exist: appium and its drivers/plugins are namespaces' for name in sorted(namespaces & owners.keys())
    ]
    if import_all:
        modules = sorted(n.removesuffix('.py').removesuffix('/__init__').replace('/', '.') for n in owners if n.endswith('.py'))
        errors += [e for e in map(_try_import, modules) if e]
        print(f'imported {len(modules)} modules from {len({w for ws in owners.values() for w in ws})} wheels')
    print('\n'.join(errors) or 'ok')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(Path(sys.argv[1]), '--import' in sys.argv))
