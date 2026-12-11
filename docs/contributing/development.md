# Development

- Code Style: [PEP-0008](https://www.python.org/dev/peps/pep-0008/)
  - Apply `ruff` as pre commit hook
  - Run `make` command for development. See `make help` output for details
- Docstring style: [Google Style](https://sphinxcontrib-napoleon.readthedocs.io/en/latest/example_google.html)

## Setup

```bash
make install-uv
exec $SHELL
make sync-dev
```

Running above commands should automatically setup the virtual environment for the project
using the default system Python version and put it into the `.venv` folder under the project root.
If you'd like to customize the Python version then run the following command before `make sync-dev`:

```bash
uv venv --python <V>
```

where `<V>` is the actual Python version, for example `3.12`.

If you want to customize the folder where uv stores the virtual environment by default
(e.g. `.venv`) then add an argument containing the destination folder path to the above command:

```bash
uv venv /venv/root/folder
```

In order to activate the newly created virtual environment you may either source it:

```bash
source /venv/root/folder/bin/activate
```

or add it to PATH:

```bash
export "PATH=/venv/root/folder/bin:$PATH"
```

## Linting And Formatting

Run linter and format checks

```bash
make check
```

Address autofixable linter and formatting issues

```bash
make fix
```

## Testing

The repository is a [uv](https://docs.astral.sh/uv/) workspace: the core is in `src/appium`, every driver and plugin is a member under
`drivers/` or `plugins/` with its own sources and tests. See [What CI runs for a change](ci.md) for how CI picks the tests.

### Unit

```bash
make unittest
```

Run in parallel (2 threads)

```bash
make unittest ARGS="-n 2"
```

Run the tests of one module, or the core without any driver or plugin installed

```bash
uv run pytest drivers/mac2
uv sync --no-group modules && make unittest-core
```

### Functional

The functional (e2e) tests live in `<module>/tests/functional` (and `test/service` for the core). They need a running Appium server
with the driver of the module, so they are never part of `make unittest`. Each one carries a `green_path` or `client_owned` marker and
a `# reason:` comment.

```bash
uv run pytest drivers/gecko/tests/functional
```

The server address comes from `APPIUM_TEST_SERVER_HOST` and `APPIUM_TEST_SERVER_PORT` (default `127.0.0.1:4723`).

## Documentation

The site is built from `docs/` with [Zensical](https://zensical.org). The repository only needs `uv` and git:

```bash
make docs-serve   # live preview
make docs-check   # the samples (ruff, mypy) and a strict build, the same as CI
```

The API reference is generated from the docstrings (Google style) of the public modules by `script/docs_api.py` before every build, so
there is nothing to maintain by hand. Link to a class or function from a page with its full name: `` [`AppiumService`][appium.webdriver.appium_service.AppiumService] ``.
A link to a name that does not exist fails the build, and so does a change of a public source that breaks the build.

### Code samples

Code that is longer than three lines does not go into a page. It lives in `docs-snippets/` as a checked Python file and a page includes
the part it needs by section name:

````markdown
```python
--8<-- "connection.py:direct-connect"
```
````

with the section marked in the file:

```python
# --8<-- [start:direct-connect]
driver = webdriver.Remote(...)
# --8<-- [end:direct-connect]
```

- `docs-snippets/` is linted with ruff and type-checked with mypy, so a renamed class or a removed method fails the change that broke it.
- A section that does not exist fails the build.
- `script/docs_check.py` fails on a new inline Python block longer than three lines. The pages that still have some are listed in
  `script/docs-legacy-inline-code.txt`; that list may only shrink.
