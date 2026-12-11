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

What it rewrites (the same list as `architecture/migration-notes.md`):

| v6 | v7 |
| --- | --- |
| `from appium.options.android import UiAutomator2Options` (and ios, mac, windows, gecko, flutter options) | `from appium.drivers.<name> import ...Options` |
| `webdriver.Remote(..., options=<options>)` | the driver class that matches the options type, when it is evident (`options = UiAutomator2Options()...`, an annotated parameter, or a call chain on the options class) |
| `AppiumBy.ANDROID_*`, `IOS_*`, `WINDOWS_UI_AUTOMATION`, `FLUTTER_INTEGRATION_*`, `IMAGE` | `UiAutomator2By`, `EspressoBy`, `XCUITestBy`, `WincoreBy`, `FlutterBy`, `ImagesBy` (`Mac2By` for `IOS_*` with `--driver mac2`) |
| `AppiumBy.CUSTOM` | `AppiumBy.of('-custom')` |
| `MobileCommand`, `MobileErrorHandler`, `MobileSwitchTo` | `AppiumCommand`, `AppiumErrorHandler`, `AppiumSwitchTo` |
| `driver.get_images_similarity(...)`, `find_image_occurrence`, `match_images_features` | `ImagesPlugin(driver).<method>(...)` |
| `driver.execute_driver(...)`, `ExecuteDriver.Result` | `ExecuteDriverPlugin(driver).execute_driver(...)`, `ExecuteDriverResult` |
| `appium.common.helper`, `appium.common.logger` | `appium._internal.helper`, `appium._internal.logger` |
| `appium.webdriver.extensions.flutter_integration.*` | `appium.drivers.flutter_integration.extensions.*` |

What it only reports (`path:line: manual: ...`), because guessing would be wrong:

- imports of the shared device modules (`appium.webdriver.extensions.android.*`, `applicationstate`, `clipboard_content_type`,
  `connectiontype`, `extensions.{applications,clipboard,...}`) that every driver now carries a copy of: pass `--driver <name>` to
  resolve them for that driver;
- `webdriver.Remote(...)` calls whose options type is not evident;
- `WindowsOptions`, deep imports of option mixins that no longer exist, and the capabilities that were removed from
  `XCUITestOptions`.

Dependencies (`pip install appium-python-client-<driver>`) are not rewritten.
`--check` exits with 1 when anything would change or needs attention, for use in CI.
