# Phase 0 spike: PEP 420 namespace + uv workspace (D5)

**Verdict: PEP 420 namespace works; the one-top-level-package-per-distribution fallback is not needed.**
Setup: core `7.0.0b1` + `appium-python-client-mac2-driver` `1.0.0b1`, hatchling, uv 0.8.5, Python 3.12/3.14, selenium 4.55.

## Layout that worked
```toml
# root pyproject (core)
[tool.uv.workspace]
members = ["drivers/*"]
[tool.hatch.build.targets.wheel]
packages = ["src/appium"]            # no src/appium/__init__.py, no appium/drivers/__init__.py
# drivers/mac2/pyproject.toml
dependencies = ["Appium-Python-Client>=7.0.0b0,<8"]
[tool.uv.sources]
Appium-Python-Client = { workspace = true }
[tool.hatch.build.targets.wheel]
packages = ["src/appium"]            # drivers/mac2/src/appium/drivers/mac2/{__init__.py,py.typed,...}
```
Core `py.typed` in `appium/`, leaf `py.typed` in `appium/drivers/<name>/` (mypy treats core's marker as covering `appium.*`; keep both for PEP 561/pyright).

## Evidence
- Wheels: core 350 files, leaf 12, no overlaps, no `appium/__init__.py` / `appium/drivers/__init__.py`. CI check: `check_wheels.py dist/*.whl` (flags paths owned by two wheels and forbidden `__init__.py`).
- Editable (`uv sync --all-packages`, `pip install -e`), mixed, and non-editable wheel installs all import `appium.webdriver` and `appium.drivers.mac2`. Uninstalling the leaf keeps core working. Upgrade from 6.7.3 (which ships `appium/__init__.py`) works with pip and uv.
- Today's `appium/__init__.py` has no exports, so `from appium import webdriver` is unaffected. `appium.version` reads the distribution metadata: keep the name `Appium-Python-Client`.
- mypy: no config needed when both are installed; path-based runs need `namespace_packages`, `explicit_package_bases`, `mypy_path = ["src", "drivers/<name>/src", ...]`.
- pytest: use `--import-mode=importlib`; never name a test dir `test` (stdlib shadowing, prepend-mode collisions): use `tests` per member.
- PEP 440: `>=7.0,<8` never matches `7.0.0b1`; **use `>=7.0.0b0,<8`** (still accepts 7.x finals, excludes 8.0.0b*). pip then installs betas without `--pre`; uv needs `--prerelease=allow`, `[tool.uv] prerelease="allow"` or a direct `Appium-Python-Client>=7.0.0b0` requirement. Document in the beta install instructions.

## Gotchas to act on
1. Core sdist includes `drivers/` unless `[tool.hatch.build.targets.sdist]` include/exclude restricts it.
2. A leaf installed `--no-deps` without core fails at import; empty `appium/drivers/` dirs remain after uninstall (harmless).
3. Check `docs/` (Sphinx apidoc) separately for `__file__`/`__path__` assumptions; none found in `appium/` or `script/`.
4. One existing core test (`test_create_session_register_uridirect_with_appium_prefix`) failed on Python 3.14 in the spike (`SSLContext.settimeout`), environmental, not layout related.
