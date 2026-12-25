"""List the public methods of every module that no unit test of that module asserts on the wire (a work list, not a gate yet).

Heuristic, by name: a member counts as covered when some test function of the module calls `.<member>(` (or reads `.<member>`) and
the same test asserts a request (a method that sends no request only has to be called by a test) (`assert_last_wire`, request body/`last_request`, `assert_called`). Option mixins are skipped: the
reflective checks of `appium_testkit.option_contract` cover them, through the `options_test.py` of each driver.

Usage: python script/audit_unit_tests.py [--summary]
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIRE_MARKERS = (
    'last_wire',
    'get_httpretty_request_body',
    'last_request',
    'latest_requests',
    'assert_called',
    'request_body',
)
SKIP_DIRS = {'options', 'protocols'}  # capability mixins, protocol stubs
PLUMBING = {'command_executor', 'execute'}
# a method whose body sends no request is covered by any test that calls it
REQUEST_MARKERS = ('execute(', 'execute_script(', '_execute(', 'command_executor', 'self.driver')
# (name, source dirs, test dirs); the core tests also cover the cross-module integration tests
UNITS = [('core', [ROOT / 'src' / 'appium'], [ROOT / 'test' / 'unit', ROOT / 'test' / 'integration'])]
UNITS += [
    (f'{kind}/{module.name}', [module / 'src' / 'appium' / kind / module.name], [module / 'tests'])
    for kind in ('drivers', 'plugins')
    for module in sorted((ROOT / kind).glob('*'))
    if (module / 'src').is_dir()
]


def public_members(source_dirs: list[Path], skip: set[str]):
    for base in source_dirs:
        for path in sorted(base.rglob('*.py')):
            parts = path.relative_to(base).parts
            if skip & set(parts) or 'drivers' in parts or 'plugins' in parts:
                continue
            source = path.read_text(encoding='utf-8')
            for cls in (n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.ClassDef)):
                if cls.name.startswith('_') or cls.name.endswith('Option') or cls.name.endswith('Options'):
                    continue
                for fn in cls.body:
                    if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.name.startswith('_'):
                        continue
                    decorators = {getattr(d, 'id', getattr(d, 'attr', '')) for d in fn.decorator_list}
                    # pure helpers have no request to assert; the plugin classes only forward to the wrapped driver
                    if decorators & {'staticmethod', 'classmethod'} or fn.name in PLUMBING:
                        continue
                    body = ast.get_source_segment(source, fn) or ''
                    pure = not any(marker in body for marker in REQUEST_MARKERS)
                    yield path.relative_to(ROOT).as_posix(), cls.name, fn.name, pure


def contract_attributes() -> set[str]:
    """The driver methods called by the shared Android wire contract in the testkit"""
    path = ROOT / 'testkit' / 'src' / 'appium_testkit' / 'android_contract.py'
    return {
        n.attr
        for fn in ast.walk(ast.parse(path.read_text(encoding='utf-8')))
        if isinstance(fn, ast.Lambda)
        for n in ast.walk(fn)
        if isinstance(n, ast.Attribute)
    }


def tests_of(test_dirs: list[Path]):
    """(called attribute names, asserts the wire) per test function"""
    for base in test_dirs:
        for path in sorted(base.rglob('*_test.py')) + sorted(base.rglob('test_*.py')):
            if 'functional' in path.parts or 'architecture' in path.parts:
                continue
            source = path.read_text(encoding='utf-8')
            tree = ast.parse(source)
            for fn in (n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
                if not fn.name.startswith('test'):
                    continue
                text = ast.get_source_segment(source, fn) or ''
                attrs = {n.attr for n in ast.walk(fn) if isinstance(n, ast.Attribute)}
                if 'mobile_contract' in source or 'android_contract' in source:  # table-driven: the lambdas of the cases
                    attrs |= {
                        n.attr
                        for lam in ast.walk(tree)
                        if isinstance(lam, ast.Lambda)
                        for n in ast.walk(lam)
                        if isinstance(n, ast.Attribute)
                    }
                    if 'android_contract' in source:
                        attrs |= contract_attributes()
                    text += ' assert_last_wire'
                yield attrs, any(m in text for m in WIRE_MARKERS) or 'by_' in text


def main() -> None:
    summary = '--summary' in sys.argv
    total_gaps = 0
    for name, sources, tests in UNITS:
        members = list(public_members(sources, SKIP_DIRS))
        wire, referenced = set(), set()
        for attrs, asserts in tests_of(tests):
            referenced |= attrs
            if asserts:
                wire |= attrs
        gaps = [m for m in members if m[2] not in wire and not (m[3] and m[2] in referenced)]
        total_gaps += len(gaps)
        print(f'{name}: {len(members) - len(gaps)}/{len(members)} public methods asserted on the wire')
        if not summary:
            for path, cls, fn, _ in gaps:
                print(f'    {cls}.{fn}  ({path})' + ('' if fn in referenced else '  [not referenced]'))
    print(f'gaps: {total_gaps}')


if __name__ == '__main__':
    main()
