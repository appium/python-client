# Migrating from v6 to v7

v7 splits the client into a small core, `Appium-Python-Client`, and one distribution per automation driver and per plugin. The core has
the WebDriver, the options base, the connection and the extension API; everything that belongs to one driver (its options, its device
commands, its locators) moved into that driver's package. The import paths changed, `webdriver.Remote` no longer has the device
commands, and the image and execute-driver commands moved to plugins.

For most test code the migration is three steps: install the drivers you use, let the [codemod](#step-2-run-the-codemod) rewrite the
imports and the session classes, and fix what it reports.

## Requirements

- The Python and Selenium versions of v7 are in [compatibility](../compatibility.md), together with the Appium servers it supports.

## Step 1: Install the Drivers

The core no longer contains the drivers. Install the ones you use with extras:

```shell
pip install "Appium-Python-Client[uiautomator2,xcuitest]"
```

The extras and distributions are listed on the [installation](../getting-started/installation.md) page. A module that moved is no longer in
the core wheel, but its import path is `appium.drivers.<name>` / `appium.plugins.<name>`, which the codemod writes for you.

## Step 2: Run the Codemod

`tools/migrate_v6_to_v7` is a [libcst](https://libcst.readthedocs.io/) script in this repository. It is a development tool and is not part
of the published wheel, so run it from a checkout:

```shell
git clone https://github.com/appium/python-client && cd python-client
# dry run: prints a unified diff and the places that need a human
uv run python -m tools.migrate_v6_to_v7 path/to/your/tests
# apply, telling it which driver your sessions use
uv run python -m tools.migrate_v6_to_v7 --write --driver uiautomator2 path/to/your/tests
# afterwards: merge and sort the generated imports, drop the ones that are unused
ruff check --select I,F401 --fix path/to/your/tests
```

`--check` exits with 1 when anything would change or needs attention, for use in CI. Dependencies are not rewritten (step 1).

**It rewrites**

| v6 | v7 |
| --- | --- |
| `from appium.options.android import UiAutomator2Options` (and the iOS, Mac, Windows, Gecko and Flutter options) | `from appium.drivers.<name> import ...Options` |
| `webdriver.Remote(..., options=<options>)` | the driver class that matches the options type, when it is evident (`options = UiAutomator2Options()...`, an annotated parameter or a call chain on the options class) |
| `AppiumBy.ANDROID_*`, `IOS_*`, `WINDOWS_UI_AUTOMATION`, `FLUTTER_INTEGRATION_*`, `IMAGE` | `UiAutomator2By`, `EspressoBy`, `XCUITestBy`, `WincoreBy`, `FlutterBy`, `ImagesBy` (`Mac2By` for `IOS_*` with `--driver mac2`) |
| `AppiumBy.CUSTOM` | `AppiumBy.of('-custom')` |
| `MobileCommand`, `MobileErrorHandler`, `MobileSwitchTo` | `AppiumCommand`, `AppiumErrorHandler`, `AppiumSwitchTo` |
| `driver.get_images_similarity(...)`, `find_image_occurrence`, `match_images_features` | `ImagesPlugin(driver).<method>(...)` |
| `driver.execute_driver(...)`, `ExecuteDriver.Result` | `ExecuteDriverPlugin(driver).execute_driver(...)`, `ExecuteDriverResult` |
| `appium.common.helper`, `appium.common.logger` | `appium._internal.helper`, `appium._internal.logger` |
| `appium.webdriver.extensions.flutter_integration.*` | `appium.drivers.flutter_integration.extensions.*` |

**It only reports** (`path:line: manual: ...`), because guessing would be wrong:

- imports of the shared device modules (`appium.webdriver.extensions.android.*`, `applicationstate`, `clipboard_content_type`,
  `connectiontype`, `extensions.{applications,clipboard,...}`) that every driver now carries a copy of: pass `--driver <name>` to resolve
  them for that driver;
- `webdriver.Remote(...)` calls whose options type is not evident;
- `WindowsOptions`, deep imports of option mixins that no longer exist, and the capabilities that were removed from `XCUITestOptions`.

## Step 3: Fix What the Codemod Reports

Use the sections below as the reference for each item. Then run your tests; a missing method on a driver (`AttributeError`) usually means the
session is still a plain `webdriver.Remote` or the driver class does not serve that command (see
[device commands](#device-commands-are-on-the-driver-class)).

## What Changed

### Where Things Moved

| Driver | v6 | v7 |
| --- | --- | --- |
| UiAutomator2 | `appium.options.android.UiAutomator2Options` | `appium.drivers.uiautomator2`: `UiAutomator2Options`, `UiAutomator2Driver`, `UiAutomator2By` |
| Espresso | `appium.options.android.EspressoOptions` | `appium.drivers.espresso`: `EspressoOptions`, `EspressoDriver`, `EspressoBy` |
| XCUITest | `appium.options.ios.XCUITestOptions` | `appium.drivers.xcuitest`: `XCUITestOptions`, `XCUITestDriver`, `XCUITestBy` |
| Safari | `appium.options.ios.SafariOptions` | `appium.drivers.safari`: `SafariOptions`, `SafariDriver` |
| Mac2 | `appium.options.mac.Mac2Options` | `appium.drivers.mac2`: `Mac2Options`, `Mac2Driver`, `Mac2By` |
| WinCore | `appium.options.windows.WincoreOptions` | `appium.drivers.wincore`: `WincoreOptions`, `WincoreDriver`, `WincoreBy` |
| Gecko | `appium.options.gecko.GeckoOptions` | `appium.drivers.gecko`: `GeckoOptions`, `GeckoDriver` |
| Flutter Integration | `appium.options.flutter_integration.FlutterOptions`, `appium.webdriver.extensions.flutter_integration` | `appium.drivers.flutter_integration`: `FlutterOptions`, `FlutterIntegrationDriver`, `FlutterBy`; the commands in `appium.drivers.flutter_integration.extensions` |
| Chromium | (new) | `appium.drivers.chromium`: `ChromiumOptions`, `ChromiumDriver` |
| Images | `appium.webdriver.extensions.images_comparison.ImagesComparison` | `appium.plugins.images`: `ImagesPlugin`, `ImagesMixin`, `ImagesBy`, `ImagesSetting` |
| Execute driver | `appium.webdriver.extensions.execute_driver.ExecuteDriver` | `appium.plugins.execute_driver`: `ExecuteDriverPlugin`, `ExecuteDriverMixin`, `ExecuteDriverResult` |
| Storage | (new) | `appium.plugins.storage`: `StorageClient` |
| Flutter | (new) | `appium.plugins.flutter`: `FlutterPlugin`, `FlutterMixin`, `FlutterOption`, `FlutterConfig`, `FlutterFinder` |
| Detox XCUITest | (new) | `appium.plugins.detox_xcuitest`: `DetoxXcuitestPlugin`, `DetoxXcuitestMixin`, `DetoxOption`, `DetoxConfig`, `DetoxContext`, `DetoxBy` |

The `appium.options.android`, `.ios`, `.mac`, `.windows`, `.gecko` and `.flutter_integration` packages are removed, and so are the deep
paths into them (`appium.options.android.uiautomator2.base` and so on). Each driver has its own copies of the option mixins it uses under
`appium.drivers.<name>.options`.

`appium.options.common` only keeps `AppiumOptions`, `SupportsCapabilities` and the W3C and base-driver capability mixins
(`automationName`, `browserName`, `eventTimings`, `fullReset`, `newCommandTimeout`, `noReset`, `printPageSourceOnFindFailure`). The
other 17 mixins were only used by the driver options.

### Locators

`AppiumBy` keeps only the cross-platform strategies (`ACCESSIBILITY_ID` plus Selenium's `By` constants). The platform strategies are on
the driver's own `*By` class, which extends `AppiumBy` (so `UiAutomator2By.ACCESSIBILITY_ID` and `UiAutomator2By.XPATH` work too). The
constant names are unchanged, only the class differs:

| v6 | v7 |
| --- | --- |
| `AppiumBy.ANDROID_PREDICATE`, `ANDROID_CLASS_CHAIN`, `ANDROID_UIAUTOMATOR` | `UiAutomator2By` |
| `AppiumBy.ANDROID_VIEWTAG`, `ANDROID_DATA_MATCHER`, `ANDROID_VIEW_MATCHER`, `ANDROID_TEXT` | `EspressoBy` |
| `AppiumBy.IOS_PREDICATE`, `IOS_CLASS_CHAIN` | `XCUITestBy`, or `Mac2By` for Mac2 |
| `AppiumBy.WINDOWS_UI_AUTOMATION` | `WincoreBy` |
| `AppiumBy.FLUTTER_INTEGRATION_*` | `FlutterBy` |
| `AppiumBy.IMAGE` | `ImagesBy` (images plugin) |

- `AppiumBy.CUSTOM` is removed (no Appium server component supported it); use `AppiumBy.of('-custom')` if you need the string.
- `ByType` is now `str` (it was a closed `Literal`); `AppiumBy.of(strategy)` names a strategy that has no constant.
- The Safari, Gecko and Chromium drivers have no strategies beyond W3C, so they have no `*By` class.

### `webdriver.Remote` Is the Generic Base Driver

`appium.webdriver.WebDriver` (`webdriver.Remote`) now only has what every Appium session supports: session, capabilities and status,
settings, contexts, logs and log events, action helpers, `orientation` and `add_commands` / extensions. Any Appium driver works with it
and with `AppiumOptions`, but the device commands are on the driver classes.

#### Device Commands Are on the Driver Class

The 18 device mixins moved into the driver packages (`appium.drivers.<name>.extensions`). Use the driver class of your session
(`UiAutomator2Driver`, `EspressoDriver`, `XCUITestDriver`, ...) to get them back. A command that only exists on one platform is no longer
on drivers that do not serve it, for example `press_keycode` on XCUITest or `touch_id` on the Android drivers.

- Removed from the core, with a copy in each driver that serves them: `appium.webdriver.extensions.android` (`Activities`, `Common`,
  `Display`, `Gsm`, `Network`, `Performance`, `Power`, `Sms`, `SystemBars`, `nativekey`),
  `appium.webdriver.extensions.{applications, clipboard, device_time, execute_mobile_command, hw_actions, keyboard, location, remote_fs, screen_record}`
  and the constants `appium.webdriver.applicationstate.ApplicationState`, `appium.webdriver.clipboard_content_type.ClipboardContentType`
  and `appium.webdriver.connectiontype.ConnectionType` (they are in `<driver>.extensions.applicationstate`, `.clipboard_content_type`
  and, for the two Android drivers, `.connectiontype`).
- UiAutomator2 and Espresso have the same Android set, except `Common.open_notifications`, which only UiAutomator2 serves. `battery_info`
  (`ExecuteMobileCommand`) is on UiAutomator2 and XCUITest. The iOS-only commands (`press_button`, `touch_id`,
  `toggle_touch_id_enrollment`) are on XCUITest only.
- Mac2 and Safari have the screen recording (`ScreenRecord`) and nothing else beyond `WebDriver`.
- `AppiumCommand` keeps only the base-driver command names (session, status, settings, contexts, log events, logs, orientation,
  element). The 45 constants that nothing referenced or that belong to a driver are removed, and `COMPARE_IMAGES` and `EXECUTE_DRIVER`
  went with the plugins.
- `WebElement.location_in_view` is deprecated (the route is driver-only and deprecated); use `element.rect` or `element.location`.
  `WebDriver.orientation` stays because the base driver still serves `/orientation`.

### Options

- `UiAutomator2Options` and `EspressoOptions` no longer offer `skip_log_capture` (it is an XCUITest capability the Android drivers
  ignore); use `skip_logcat_capture`. `EspressoOptions` no longer offers `mjpeg_screenshot_url` (UiAutomator2 only). `remote_adb_host`
  is deprecated on both, as in the server drivers.
- `EspressoOptions` gains `disable_window_animation`, `skip_device_initialization` and `skip_server_installation` (the Espresso driver
  honours them; the client only offered them on UiAutomator2).
- `XCUITestOptions` drops eight capabilities that the driver no longer supports on Appium 3 and 4: `launch_with_idb`,
  `simple_is_visible_check`, `include_device_caps_to_session_info`, `webkit_response_timeout` (never supported), `app_install_strategy`,
  `calendar_access_authorized`, `use_simple_build_test` and `wait_for_quiescence` (use `wait_for_idle_timeout` instead).
  `safari_socket_chunk_size` is deprecated: the driver removed `safariSocketChunkSize` in 13.0.0 and it only has an effect with Appium 3.
  `skip_log_capture` is offered by `XCUITestOptions` only.
- `SafariOptions` still defaults to `platformName: iOS`; set `options.platform_name = 'mac'` for desktop Safari.
- `WindowsOptions` (`automationName: Windows`, WinAppDriver) is removed with no replacement: use `WincoreOptions` with the WinCore driver.
  The four types it shared with WinCore (`app_arguments`, `app_top_level_window`, `app_working_dir`, `wait_for_app_launch`) are in
  `appium.drivers.wincore.options`.

### Plugins

- `WebDriver` (and so `webdriver.Remote` and every driver class) no longer has `match_images_features`, `find_image_occurrence`,
  `get_images_similarity` or `execute_driver`. Wrap any driver instead: `ImagesPlugin(driver).get_images_similarity(a, b)`,
  `ExecuteDriverPlugin(driver).execute_driver(script=...)`. `plugin.driver` is still the exact driver you passed in.
- Each plugin registers its route on the wrapped driver instance in the constructor (`driver.add_commands`, default
  `ClashPolicy.FAIL`; registering the same route again is a no-op). Nothing is shared between drivers and nothing is discovered.
- To keep the old call style, mix the plugin into your own driver class: `class MyDriver(UiAutomator2Driver, ImagesMixin, ExecuteDriverMixin): ...`.
- `ExecuteDriver.Result` is `ExecuteDriverResult`. New: `ImagesSetting` (the names of the plugin settings for `driver.update_settings`) and
  the `CanAddCommands` protocol in `appium.protocols.webdriver`.
- The storage plugin client `StorageClient` is new; see the [storage plugin](../plugins/storage.md).
- The Flutter plugin client `FlutterPlugin` is new; see the [Flutter plugin](../plugins/flutter.md).

### Extension API

- `ExtensionBase` methods are bound to the driver **instance**, not to `WebDriver` (no more class-wide `setattr`). Code that relied on one
  driver's extension method appearing on other drivers must pass `extensions=[...]` to each driver.
- An extension whose method name is already taken (a driver method, for example `quit`) raises `ValueError`. Set
  `clash_policy = ClashPolicy.REPLACE` (or `KEEP_EXISTING`) on the extension class to override explicitly:
  `from appium.webdriver.clash_policy import ClashPolicy`.
- New `driver.add_commands({name: (method, url)}, policy=ClashPolicy.FAIL)` registers commands for one driver instance. A command name
  that is already registered (W3C included) with a different definition raises unless a policy is given.
- Each `AppiumConnection` owns its command table (Selenium shares one dict between all connections), so commands registered by one driver no
  longer appear in other drivers.

See [Writing a driver client](../extending/driver-client.md) if you maintain a client for your own driver.

### Renames and Internals

- `appium.webdriver.mobilecommand.MobileCommand` is `appium.webdriver.appium_command.AppiumCommand` (no alias). `MobileErrorHandler` is
  `AppiumErrorHandler` and `MobileSwitchTo` is `AppiumSwitchTo`, in the same modules. The `mobile:` execute prefix and
  `ExecuteMobileCommand` are unchanged.
- `appium.common.helper` and `appium.common.logger` are private now: `appium._internal.helper` and `appium._internal.logger`. The logger
  name changed from `appium.common.logger` to `appium._internal.logger`, and the drivers log through `logging.getLogger(__name__)`
  (`appium.drivers.<name>.extensions.<module>`). Private helpers that only one driver used moved into it (`extract_const_attributes` into
  the `gsm` and `network` extensions of the Android drivers, `encode_file_to_base64` into the Flutter extension).

### Public and Private Modules

Every public module defines `__all__`, so `from appium.<module> import *` only brings in the documented names (it used to bring in every
imported name too). The list of public and private core modules is on the [public modules](../extending/public-modules.md) page: modules
under `appium._internal` and `appium.webdriver.locator_converter` are private and may change without notice.

### Packaging

- `appium`, `appium.drivers` and `appium.plugins` are namespace packages (PEP 420): the core wheel ships no `appium/__init__.py`, and
  each driver or plugin distribution adds its own package next to it. `import appium.drivers.mac2` works the same as before.
- Every module depends on the core by a range within its major version, and the core extras pin the modules the same way. The core and
  every module have their own version, tag and release: see [release procedure](../contributing/release.md).
