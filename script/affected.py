"""Decide which tests CI runs for a change, from the workspace graph: modules depend on the core only.

- a change to a module (`drivers/<name>`, `plugins/<name>`) runs the tests and the e2e jobs of that module;
- a change to anything else that is not ignored (core, testkit, root configuration, scripts, workflows) runs everything;
- documentation-only changes run nothing. `.github/ci-scopes.json` lists the exceptions.

Usage: git diff --name-only BASE HEAD | python script/affected.py [--all]
Prints one JSON object (the outputs of the `changes` job):
  scope        "none" | "modules" | "all"
  unit         true when any unit test runs
  core         true when the core and everything depending on it must be tested
  modules      the module directories whose tests run, e.g. ["drivers/mac2"]
  pytest_args  the paths for `pytest` when only some tests run; empty with scope "all" means the whole suite
  e2e          the functional jobs to run, e.g. ["xcuitest_test"]
"""

import fnmatch
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / '.github' / 'ci-scopes.json').read_text())


def _matches(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, p) or (p.endswith('/**') and path.startswith(p[:-2])) for p in patterns)


def module_dirs() -> list[str]:
    return sorted(
        p.parent.relative_to(ROOT).as_posix() for kind in ('drivers', 'plugins') for p in (ROOT / kind).glob('*/pyproject.toml')
    )


def e2e_jobs(modules: list[str], everything: bool) -> list[str]:
    jobs = {job for scope, scoped in CONFIG['e2e'].items() for job in scoped if everything or scope in modules}
    return sorted(jobs)


def affected(changed: list[str], everything: bool = False) -> dict:
    modules = module_dirs()
    touched: set[str] = set()
    own_tests: set[str] = set()  # the tests of what only they depend on: the sample, the codemod
    for path in changed:
        if _matches(path, CONFIG['ignore']) and path not in CONFIG['keep']:
            continue
        owner = next((m for m in modules if path == m or path.startswith(m + '/')), None)
        if owner:
            touched.add(owner)
        elif tests := next((t for pattern, t in CONFIG['unit_only'].items() if _matches(path, [pattern])), None):
            own_tests.add(tests)
        elif path.startswith('test/service/'):
            touched.add('test/service')  # an e2e-only scope, no unit tests
        else:
            everything = True
    run_modules = modules if everything else sorted(touched & set(modules))
    # the cross-module tests run whenever a module runs; the core tests (test/unit, testkit) only for the core
    pytest_args = [] if everything else [*(['test/integration'] if run_modules else []), *run_modules, *sorted(own_tests)]
    unit = everything or bool(pytest_args)
    e2e = e2e_jobs(sorted(touched), everything)
    return {
        'scope': 'all' if everything else 'modules' if (unit or e2e) else 'none',
        'unit': unit,
        'core': everything,
        'modules': run_modules,
        'pytest_args': ' '.join(pytest_args),
        'e2e': e2e,
    }


def main() -> None:
    changed = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    print(json.dumps(affected(changed, everything='--all' in sys.argv)))


if __name__ == '__main__':
    main()
