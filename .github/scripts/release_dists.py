"""Group the built distributions of a release by PyPI project, for the upload jobs of publish.yml.

Prints GitHub step outputs: `core=<files of the core>` and `modules=<matrix JSON>`. A module is uploaded from the
GitHub environment named after its unit (`mac2-driver`), because PyPI registers one pending publisher per
(repository, workflow, environment). The core has no environment.
"""

import json
import re
import sys
from pathlib import Path

CORE = 'appium_python_client'
FILENAME = re.compile(r'^(?P<project>.+?)-\d')


def project_of(filename: str) -> str:
    match = FILENAME.match(filename)
    if match is None:
        raise ValueError(f'{filename} is not a wheel or an sdist')
    return re.sub(r'[-_.]+', '_', match['project']).lower()


def environment_of(project: str) -> str:
    return project.removeprefix(f'{CORE}_').replace('_', '-')


def plan(filenames: list[str]) -> dict:
    by_project: dict[str, list[str]] = {}
    for name in sorted(filenames):
        by_project.setdefault(project_of(name), []).append(name)
    modules = [
        {'environment': environment_of(project), 'files': ' '.join(files)}
        for project, files in by_project.items()
        if project != CORE
    ]
    return {'core': ' '.join(by_project.get(CORE, [])), 'modules': {'include': modules}}


def main(directory: str) -> None:
    result = plan([p.name for p in Path(directory).iterdir() if p.suffix in ('.whl', '.gz')])
    print(f'core={result["core"]}')
    print(f'modules={json.dumps(result["modules"], separators=(",", ":"))}')
    print(f'has_modules={str(bool(result["modules"]["include"])).lower()}')


if __name__ == '__main__':
    main(sys.argv[1])
