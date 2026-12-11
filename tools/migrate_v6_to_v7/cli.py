"""Command line entry point: `python -m tools.migrate_v6_to_v7 [--write] [--driver NAME] PATH...`."""

from __future__ import annotations

import argparse
import difflib
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

import libcst as cst
from libcst.metadata import MetadataWrapper

from .transformer import Finding, Scan, V7Transformer


def migrate_source(source: str, driver: str | None = None) -> tuple[str, list[Finding]]:
    """Return the migrated source and the places that need a human."""
    module = cst.parse_module(source)
    scan = Scan()
    module.visit(scan)
    module.visit(scan)  # twice: an assignment can come after the call that uses its variable
    transformer = V7Transformer(scan, driver=driver)
    migrated = MetadataWrapper(module).visit(transformer)
    return migrated.code, transformer.findings


def _python_files(paths: Iterable[str]) -> Iterable[Path]:
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            yield from sorted(p for p in path.rglob('*.py') if not {'.venv', 'site-packages'} & set(p.parts))
        elif path.suffix == '.py':
            yield path


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='python -m tools.migrate_v6_to_v7',
        description='Rewrite code written against Appium Python client 6.x for 7.x. Prints a diff unless --write is given.',
    )
    parser.add_argument('paths', nargs='+', help='files or directories')
    parser.add_argument('--write', action='store_true', help='apply the changes instead of printing a diff')
    parser.add_argument(
        '--driver',
        help='the driver of your session (uiautomator2, espresso, xcuitest, mac2, ...): resolves the modules that '
        'every driver now carries a copy of, and sends the iOS locators to Mac2By for mac2. '
        'Without it those places are only reported',
    )
    parser.add_argument('--check', action='store_true', help='exit with 1 if anything would change or needs attention')
    args = parser.parse_args(argv)

    changed_files = 0
    manual = 0
    for path in _python_files(args.paths):
        source = path.read_text(encoding='utf-8')
        try:
            migrated, findings = migrate_source(source, args.driver)
        except cst.ParserSyntaxError as e:
            print(f'{path}: skipped, cannot parse: {e}', file=sys.stderr)
            continue
        for finding in findings:
            print(f'{path}:{finding.line}: manual: {finding.message}')
        manual += len(findings)
        if migrated == source:
            continue
        changed_files += 1
        if args.write:
            path.write_text(migrated, encoding='utf-8')
            print(f'{path}: migrated')
        else:
            sys.stdout.writelines(
                difflib.unified_diff(
                    source.splitlines(keepends=True), migrated.splitlines(keepends=True), f'a/{path}', f'b/{path}'
                )
            )
    verb = 'migrated' if args.write else 'would change'
    print(f'{changed_files} file(s) {verb}, {manual} place(s) need manual attention', file=sys.stderr)
    return 1 if args.check and (changed_files or manual) else 0
