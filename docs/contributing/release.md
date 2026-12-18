# Releasing

The core and every driver or plugin are separate distributions with their own version, tag and changelog. A unit is released
by [python-semantic-release](https://python-semantic-release.readthedocs.io) from its own directory with the
`conventional-monorepo` parser; only the commits that touch the unit's paths count (core: everything except `drivers/`, `plugins/` and `uv.lock`).

| Unit | Directory | Tag | PyPI version on `beta` (`N` counts the prereleases) |
| --- | --- | --- | --- |
| Core `Appium-Python-Client` | `.` | `v<X.Y.Z>-beta.N` | `X.Y.ZbN` |
| Module, e.g. `appium-python-client-uiautomator2-driver` | `drivers/uiautomator2` | `uiautomator2-driver-v<X.Y.Z>-beta.N` | `X.Y.ZbN` |

- The `0.0.0` in a module's `pyproject.toml` is a placeholder: the first release of a module is `1.0.0`. A `feat` in a module never bumps the core, and a core release never forces a module release: a module pins the core by a range within its major version, and the core extras pin the modules the same way.
- Who triggers what (the same model as the Java client): **modules release automatically** on every push to `master`, from the
  conventional commits that touched them; nothing is released for a module without releasable commits. The **core is released by
  hand only**: run the `Release` workflow (`workflow_dispatch`) from `master` or `beta`; it checks the actor against a maintainer
  allowlist in `publish.yml`. Inputs: `dry_run` (default on) and `units` (`core,mac2-driver,...`; core and all modules by default).
  A manual run from `beta` with `dry_run` off releases the next `-beta.N` of the selected units.
- `.github/workflows/publish.yml` runs one release at a time (every release commit touches `uv.lock`). It releases the core (manual runs
  only), then `.github/scripts/release.sh version` releases each module in turn and builds the distributions, which are kept as an artifact.
  Separate jobs then upload them to PyPI (one for the core and one per module, each from the GitHub environment named after its unit:
  `mac2-driver`, `storage-plugin`, ...), and after the uploads a last job creates the GitHub releases from the same artifact. Each of
  these can be repeated with "Re-run failed jobs" without a new build. A push to `beta` is only a dry run (`--noop`) until the PyPI projects and their trusted publishers exist.
- **Documentation** follows the core: when a stable core release is published (not a prerelease, not a dry run), `publish.yml` calls
  `docs.yml`, which builds the docs from the release tag and publishes them with `mike` as `<major>.<minor>` (patch releases update the
  same version) with the alias `latest`, and makes `latest` the version the site root redirects to. `dev` (from `master`) and `beta` (from
  `beta`) are published on every docs change of those branches. A failed docs job can be repeated with "Re-run failed jobs".
- Each new distribution needs a PyPI project with a trusted publisher before its first real release; this is done by a PyPI owner of the organization.
  PyPI allows one pending publisher per repository, workflow and environment, and at most 3 pending ones at a time. Register a new module
  as a pending publisher with repository `appium/python-client`, workflow `publish.yml` and the environment named after its unit (the core has
  none), then release it: the first upload creates the project. Register the next ones once their predecessors are released.
- Locally: `.github/scripts/release.sh version --noop [--units mac2-driver]` on a branch whose name matches `beta` (or `master`) shows what each module would release.
