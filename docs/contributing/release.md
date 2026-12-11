# Releasing

The core and every driver or plugin are separate distributions with their own version, tag and changelog. A unit is released
by [python-semantic-release](https://python-semantic-release.readthedocs.io) from its own directory with the
`conventional-monorepo` parser; only the commits that touch the unit's paths count (core: everything except `drivers/`, `plugins/` and `uv.lock`).

| Unit | Directory | Tag | PyPI version on `beta` |
| --- | --- | --- | --- |
| Core `Appium-Python-Client` | `.` | `v7.0.0-beta.N` | `7.0.0bN` |
| Module, e.g. `appium-python-client-uiautomator2-driver` | `drivers/uiautomator2` | `uiautomator2-driver-v1.0.0-beta.N` | `1.0.0bN` |

- Modules start at `1.0.0` (the `0.0.0` in their `pyproject.toml` is a placeholder). A `feat` in a module never bumps the core, and a core release never forces a module release: modules pin the core as `>=7.0.0b0,<8` (`>=7.0,<8` after GA, in a module commit), the core extras pin the modules as `>=1.0.0b0,<2`.
- Who triggers what (the same model as the Java client): **modules release automatically** on every push to `master`, from the
  conventional commits that touched them; nothing is released for a module without releasable commits. The **core is released by
  hand only**: run the `Release` workflow (`workflow_dispatch`) from `master` or `beta`; it checks the actor against a maintainer
  allowlist in `publish.yml`. Inputs: `dry_run` (default on) and `units` (`core,mac2-driver,...`; core and all modules by default).
  A manual run from `beta` with `dry_run` off releases the next `-beta.N` of the selected units.
- `.github/workflows/publish.yml` runs one release at a time (every release commit touches `uv.lock`). It releases the core (manual runs
  only), then `script/release.sh version` releases each module in turn, one PyPI upload publishes every built distribution, then the
  GitHub releases are created. A push to `beta` is only a dry run (`--noop`) until the PyPI projects and their trusted publishers exist.
- **Documentation** follows the core: when a stable core release is published (not a prerelease, not a dry run), `publish.yml` calls
  `docs.yml`, which builds the docs from the release tag and publishes them with `mike` as `<major>.<minor>` (patch releases update the
  same version) with the alias `latest`, and makes `latest` the version the site root redirects to. `dev` (from `master`) and `beta` (from
  `beta`) are published on every docs change of those branches. A failed docs job can be repeated with "Re-run failed jobs".
- Each new distribution needs a PyPI project with a trusted publisher (repository `appium/python-client`, workflow `publish.yml`) before its first real release; this is done by a PyPI owner of the organization.
- Locally: `script/release.sh version --noop [--units mac2-driver]` on a branch whose name matches `beta` (or `master`) shows what each module would release.

## Checklist for the first stable release (v7.0.0)

- Merge `beta` into `master`; the `Release` workflow of the core from `master` publishes `7.0.0` and, through `docs.yml`, the `7.0` docs
  with the alias `latest`; the site root then redirects to them.
- Switch the pins to `>=7.0,<8` (modules, in a module commit) and `>=1.0,<2` (core extras), and the sample and the guides that name a
  beta.
- Point the README of `master` and the repository description to https://appium.github.io/python-client/ (the 6.x site of
  `python-client-sphinx` stays as the archive; its scheduled build can be switched off).
- Pages is already served from the `docs-site` branch; nothing to change there.

