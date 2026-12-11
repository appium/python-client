"""Scaffold a module: python script/new_module.py (driver|plugin) NAME "Description"."""

import inspect
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = {'driver': 'drivers', 'plugin': 'plugins'}
LICENSE_HEADER = (ROOT / 'script' / '__init__.py').read_text()


def main(kind: str, name: str, description: str) -> None:
    module_dir = ROOT / KINDS[kind] / name
    if module_dir.exists():
        raise SystemExit(f'{module_dir} already exists')
    package = module_dir / 'src' / 'appium' / KINDS[kind] / name
    package.mkdir(parents=True)
    (module_dir / 'tests').mkdir()
    (package / 'py.typed').touch()
    (package / '__init__.py').write_text(LICENSE_HEADER)
    shutil.copy(ROOT / 'LICENSE', module_dir / 'LICENSE')
    (module_dir / 'README.md').write_text(
        f'# {description}\n\nPart of the [Appium Python client](https://github.com/appium/python-client).\n'
    )
    template = (ROOT / 'script' / 'module-template' / 'pyproject.toml.tmpl').read_text()
    slug = f'{name.replace("_", "-")}-{kind}'
    (module_dir / 'pyproject.toml').write_text(
        template.format(
            slug=slug,
            description=json.dumps(description),
            version='"0.0.0"',
            dependencies=json.dumps(['appium-python-client>=7.0.0b0,<8']),
        )
    )
    print(
        f'Created {module_dir.relative_to(ROOT)}; add it to the import-linter contracts, the root `modules` group, [tool.uv.sources], mypy_path and the extras, then run `uv lock` (script/check_modules.py lists what is missing)'
    )


if __name__ == '__main__':
    if len(sys.argv) != len(inspect.signature(main).parameters) + 1 or sys.argv[1] not in KINDS:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
