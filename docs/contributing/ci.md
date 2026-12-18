# What CI runs for a change

CI runs the tests a change can affect, not always all of them (the same idea as the Java client). The decision is made by
`.github/scripts/affected.py` from the workspace graph (every driver and plugin depends on the core only) and `.github/ci-scopes.json`:

| Changed path | Unit tests | Functional (e2e) jobs |
| --- | --- | --- |
| `drivers/<name>`, `plugins/<name>` | that module's tests plus `test/integration` | the jobs listed for it in `ci-scopes.json` (`e2e`) |
| `examples/` | the sample's tests | none |
| `tools/`, `test/unit/tools/`, `docs/migration/v6-to-v7.md` | the codemod's tests (the guide is checked against its rules) | none |
| `test/service/` | none | the jobs listed for it |
| `docs/`, every `*.md` (the README of the repository, of a module or of the sample too; except the two pages that tests read: `docs/extending/public-modules.md` and the migration guide), release/PR-title workflows | none | none |
| anything else: `src/`, `testkit/`, `test/unit`, `test/integration`, `pyproject.toml`, `uv.lock`, `script/`, other workflows | everything | all jobs |

- `unit-test.yml` and `functional-test.yml` start with a `changes` job that prints the decision. Both run the affected work on pull requests
  to `master` and `beta`; manual runs run everything, and so do pushes to `master` and `beta` for the unit tests (e2e never runs on pushes).
  Lint and the wheel check run unless the change is documentation only.
- To run what CI would run: `git diff --name-only <base> HEAD | python .github/scripts/affected.py`.
- A new e2e job needs an entry in `ci-scopes.json` (a test checks that it names a real module and a real job).
