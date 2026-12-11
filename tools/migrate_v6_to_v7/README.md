# migrate_v6_to_v7

A [libcst](https://libcst.readthedocs.io/) codemod that rewrites code written against Appium Python client 6.x for 7.x.
It is a development tool of this repository and is not part of the published wheel.

```shell
# dry run: prints a unified diff and the places that need a human
uv run python -m tools.migrate_v6_to_v7 path/to/your/tests

# apply, telling it which driver your sessions use (see below)
uv run python -m tools.migrate_v6_to_v7 --write --driver uiautomator2 path/to/your/tests

# afterwards: merge and sort the generated imports, drop the ones that are unused
ruff check --select I,F401 --fix path/to/your/tests
```

What it rewrites and what it only reports (`path:line: manual: ...`) is listed in the
[migration guide](../../docs/migration/v6-to-v7.md#step-2-run-the-codemod); a test keeps the guide and the rewrite tables in
`rules.py` consistent. Dependencies (`pip install appium-python-client-<driver>`) are not rewritten.
`--check` exits with 1 when anything would change or needs attention, for use in CI.
