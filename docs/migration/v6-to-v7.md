# v6 to v7 migration notes

Collected per change; the guide and the codemod are built from this page.

## Extension API
- `ExtensionBase` methods are now bound to the driver **instance**, not to `WebDriver` (no more class-wide `setattr`). Code that relied on one driver's
  extension method appearing on other drivers must pass `extensions=[...]` to each driver.
- An extension whose method name is already taken (a driver method, e.g. `quit`) now raises `ValueError`. Set `clash_policy = ClashPolicy.REPLACE`
  (or `KEEP_EXISTING`) on the extension class to override explicitly. `from appium.webdriver.clash_policy import ClashPolicy`.
- New `driver.add_commands({name: (method, url)}, policy=ClashPolicy.FAIL)` registers commands for one driver instance. Command names that are already
  registered (W3C included) with a different definition raise unless a policy is given.
- Each `AppiumConnection` owns its command table (Selenium shares one dict between all connections), so commands registered by one driver no longer
  appear in other drivers.

## Terminology and internals
- `appium.webdriver.mobilecommand.MobileCommand` -> `appium.webdriver.appium_command.AppiumCommand` (no alias; the codemod rewrites imports and usages).
- `MobileErrorHandler` -> `AppiumErrorHandler`, `MobileSwitchTo` -> `AppiumSwitchTo` (same modules). The `mobile:` execute prefix and `ExecuteMobileCommand` are unchanged.
- `appium.common.helper` and `appium.common.logger` moved to `appium._internal.helper` / `appium._internal.logger` (private, not public API). The logger name changed
  from `appium.common.logger` to `appium._internal.logger`.

## Locators
- `AppiumBy` keeps only the cross-platform strategies (`ACCESSIBILITY_ID` + Selenium's `By` constants). Platform strategies moved to the driver's own `*By` class, which
  extends `AppiumBy` (so `UiAutomator2By.ACCESSIBILITY_ID`/`XPATH` work too). Constant names are unchanged, only the class differs:
  - `AppiumBy.ANDROID_PREDICATE`, `ANDROID_CLASS_CHAIN`, `ANDROID_UIAUTOMATOR` -> `appium.drivers.uiautomator2.UiAutomator2By`
  - `AppiumBy.ANDROID_VIEWTAG`, `ANDROID_DATA_MATCHER`, `ANDROID_VIEW_MATCHER`, `ANDROID_TEXT` -> `appium.drivers.espresso.EspressoBy`
  - `AppiumBy.IOS_PREDICATE`, `IOS_CLASS_CHAIN` -> `appium.drivers.xcuitest.XCUITestBy` (or `appium.drivers.mac2.Mac2By` for Mac2)
  - `AppiumBy.WINDOWS_UI_AUTOMATION` -> `appium.drivers.wincore.WincoreBy`
  - `AppiumBy.FLUTTER_INTEGRATION_*` -> `appium.drivers.flutter_integration.FlutterBy`
  - `AppiumBy.IMAGE` -> `appium.plugins.images.ImagesBy`
- `AppiumBy.CUSTOM` is removed (never supported by an Appium server component); use `AppiumBy.of('-custom')` if you need the string.
- `ByType` is now `str` (was a closed `Literal`); `AppiumBy.of(strategy)` names a strategy that has no constant.

## Mac2 driver module (first driver moved)
- `appium.options.mac.Mac2Options` -> `appium.drivers.mac2.Mac2Options` (also `appium.drivers.mac2.options`); the `appium.options.mac` package is removed.
- New `appium.drivers.mac2.Mac2Driver(WebDriver)`: use it instead of `webdriver.Remote` for Mac2 sessions (the generic `Remote` loses the device mixins in a later PR).
- The Mac2-only option mixins now live in `appium.drivers.mac2.options` (`SystemHostOption` moved; `BundleIdOption`, `PrerunOption`, `PostrunOption`, `SystemPortOption` are
  copies, the originals stay in `appium.options.common` until the other drivers move). `ScreenRecord` is a copy in `appium.drivers.mac2.extensions`.

## Safari driver module
- `appium.options.ios.SafariOptions` -> `appium.drivers.safari.SafariOptions`; the `appium.options.ios.safari` package is removed (`appium.options.ios` keeps only `XCUITestOptions` until it moves).
- New `appium.drivers.safari.SafariDriver(WebDriver)` for Safari sessions (macOS, iOS, iPadOS); the Safari driver has no locator strategies beyond W3C, so there is no `SafariBy`.
- `SafariOptions` still defaults to `platformName: iOS` (what the driver itself falls back to); set `options.platform_name = 'mac'` for desktop Safari.

## Gecko driver module
- `appium.options.gecko.GeckoOptions` -> `appium.drivers.gecko.GeckoOptions`; the `appium.options.gecko` package is removed.
- New `appium.drivers.gecko.GeckoDriver(WebDriver)` for Gecko (Firefox) sessions; the Gecko driver has no extra commands or locator strategies, so there is no `GeckoBy`.

## Chromium driver module
- New `appium.drivers.chromium.ChromiumDriver(WebDriver)` and `ChromiumOptions` for the Chromium driver (Chrome, Edge and other Chromium-based browsers); nothing existed before, so this is additive.
- `ChromiumOptions` covers the driver's capabilities: `chromedriver_port`, `executable`, `executable_dir`, `verbose`, `log_path`, `disable_build_check`, `autodownload_enabled`, `use_system_executable` plus the vendor caps `chrome_options` (`goog:chromeOptions`) and `edge_options` (`ms:edgeOptions`). The browser itself is chosen with the standard `browser_name`.
- The Chromium driver has no extra commands or locator strategies, so there is no `ChromiumBy`.

## WinCore driver module
- `appium.options.windows.WincoreOptions` -> `appium.drivers.wincore.WincoreOptions`; the `appium.options.windows` package is removed.
- The legacy `appium.options.windows.WindowsOptions` (`automationName: Windows`, WinAppDriver) is removed with no replacement: use `WincoreOptions` with the WinCore driver, as in the Java client. The four types it shared with WinCore (`app_arguments`, `app_top_level_window`, `app_working_dir`, `wait_for_app_launch`) now live in `appium.drivers.wincore.options`; `app`, `prerun` and `postrun` are driver-local copies.
- New `appium.drivers.wincore.WincoreDriver(WebDriver)` for WinCore sessions; `WincoreBy` is unchanged and sits next to it.

## Flutter Integration driver module
- `appium.options.flutter_integration.FlutterOptions` -> `appium.drivers.flutter_integration.FlutterOptions`; the `appium.options.flutter_integration` package is removed.
- `appium.webdriver.extensions.flutter_integration` (`FlutterCommand`, `FlutterFinder`, `ScrollDirection`) -> `appium.drivers.flutter_integration.extensions`.
- New `appium.drivers.flutter_integration.FlutterIntegrationDriver(WebDriver)`, one class for Android and iOS Flutter sessions (the driver requires Appium 3); `FlutterBy` sits next to it.

## Espresso driver module
- `appium.options.android.EspressoOptions` -> `appium.drivers.espresso.EspressoOptions`; the `appium.options.android.espresso` package is removed and `appium.options.android` now exports only `UiAutomator2Options`.
- `EspressoOptions` no longer offers `mjpeg_screenshot_url` (UiAutomator2 only; the Espresso driver has no such capability) and `skip_log_capture` (`skipLogCapture` is an XCUITest capability; the Espresso driver ignores it). Use `skip_logcat_capture` on Android.
- `EspressoOptions.remote_adb_host` is deprecated (the driver deprecated `remoteAdbHost`).
- New `appium.drivers.espresso.EspressoDriver(WebDriver)` with its own copies of the Android and shared device mixins (`appium.drivers.espresso.extensions`: activities, applications, clipboard, common, device_time, display, gsm, hw_actions, keyboard, location, network, performance, power, remote_fs, screen_record, sms, system_bars; plus `nativekey` and `clipboard_content_type`). `Common.open_notifications` is not part of the Espresso copy (the Espresso driver has no `mobile: openNotifications`).
- The Android option mixins `EspressoOptions` uses are now local copies under `appium.drivers.espresso.options`; the originals stay in `appium.options.android.common` until UiAutomator2 moves.

## UiAutomator2 driver module
- `appium.options.android.UiAutomator2Options` -> `appium.drivers.uiautomator2.UiAutomator2Options`; the whole `appium.options.android` package (including `appium.options.android.common`) is removed. The Android option mixins live as per-driver copies in `appium.drivers.uiautomator2.options` and `appium.drivers.espresso.options`.
- `UiAutomator2Options` no longer offers `skip_log_capture` (`skipLogCapture` is an XCUITest capability; the UiAutomator2 driver ignores it). Use `skip_logcat_capture`. `remote_adb_host` is deprecated (the driver deprecated `remoteAdbHost`).
- `EspressoOptions` gains `disable_window_animation`, `skip_device_initialization` and `skip_server_installation` (the Espresso driver honours them; the client only offered them on UiAutomator2).
- New `appium.drivers.uiautomator2.UiAutomator2Driver(WebDriver)` with its own copies of the Android and shared device mixins in `appium.drivers.uiautomator2.extensions` (same set as Espresso, plus `Common.open_notifications`, which only UiAutomator2 serves).
- `appium.webdriver.extensions.android` stays in core until `webdriver.Remote` is reduced to the generic base driver.

## XCUITest driver module
- `appium.options.ios.XCUITestOptions` -> `appium.drivers.xcuitest.XCUITestOptions`; the whole `appium.options.ios` package is removed.
- `XCUITestOptions` drops eight capabilities the driver no longer supports on Appium 3 and 4: `launch_with_idb`, `simple_is_visible_check`, `include_device_caps_to_session_info`, `webkit_response_timeout` (never supported), `app_install_strategy`, `calendar_access_authorized`, `use_simple_build_test` and `wait_for_quiescence` (removed in xcuitest driver 11; use `wait_for_idle_timeout` instead of `wait_for_quiescence`).
- `XCUITestOptions.safari_socket_chunk_size` is deprecated: the driver removed `safariSocketChunkSize` in 13.0.0 and it only has an effect with Appium 3.
- `skip_log_capture` is now offered by `XCUITestOptions` only (it was dead on the Android options, see the Espresso and UiAutomator2 sections).
- New `appium.drivers.xcuitest.XCUITestDriver(WebDriver)` with its own copies of the mixins the driver serves (`appium.drivers.xcuitest.extensions`: applications, clipboard, device_time, hw_actions, keyboard, location, remote_fs, screen_record, execute_mobile_command). The iOS-only parts (`press_button`, `touch_id`, `toggle_touch_id_enrollment`) are not part of the Android drivers' copies any more, nor are the Android-only parts (`press_keycode`, `finger_print`, `toggle_location_services`) part of the XCUITest copies. `UiAutomator2Driver` gets `battery_info` through its own `ExecuteMobileCommand` copy.
- Until `webdriver.Remote` is reduced to the generic base driver it still offers every command, so existing code keeps working.

## Plugins: images and execute-driver
- `WebDriver` (and so `webdriver.Remote` and every driver class) no longer has `match_images_features`, `find_image_occurrence`, `get_images_similarity` (images plugin) or `execute_driver` (execute-driver plugin). Wrap any driver instead: `ImagesPlugin(driver).get_images_similarity(a, b)`, `ExecuteDriverPlugin(driver).execute_driver(script=...)`; `plugin.driver` is still the exact driver you passed in.
- Both plugins register their route on the wrapped driver instance in the constructor (`driver.add_commands`, default `ClashPolicy.FAIL`, registering the same route again is a no-op); nothing is shared between drivers and nothing is discovered automatically.
- To keep the old call style, mix the plugin into your own driver class: `class MyDriver(UiAutomator2Driver, ImagesMixin, ExecuteDriverMixin): ...`.
- Moved: `appium.webdriver.extensions.images_comparison.ImagesComparison` -> `appium.plugins.images.ImagesMixin` / `ImagesPlugin`; `appium.webdriver.extensions.execute_driver.ExecuteDriver` -> `appium.plugins.execute_driver.ExecuteDriverMixin` / `ExecuteDriverPlugin`; `ExecuteDriver.Result` -> `appium.plugins.execute_driver.ExecuteDriverResult`.
- New: `appium.plugins.images.ImagesSetting` (names of the plugin settings for `driver.update_settings`) and the `CanAddCommands` protocol in `appium.protocols.webdriver`.
- `AppiumCommand.COMPARE_IMAGES` and `AppiumCommand.EXECUTE_DRIVER` are removed from core (the plugins own their command names).

## Storage plugin (new)
- New `appium.plugins.storage.StorageClient` for the Appium storage plugin (`--use-plugins=storage`): `add(file, name=None)`, `list()`, `delete(name)`, `reset()`. It needs no session: create it from the server address or a client config (`StorageClient('http://127.0.0.1:4723/wd/hub')`) or from a driver (`StorageClient.from_driver(driver)`, same address, authentication and proxy; it stays usable after `driver.quit()`).
- Route roots are tried newest first (under the server base path, the server root, then the legacy `/storage` prefix); the first one that does not answer 404 is remembered.
- Uploads use the plugin's web sockets through `websocket-client` (already a dependency of Selenium).

## `webdriver.Remote` is the generic base driver
- `appium.webdriver.WebDriver` (`webdriver.Remote`) now only has what every Appium session supports: session/capabilities/status, settings, contexts, logs and log events, action helpers, `orientation`, `add_commands`/extensions. The 18 device mixins moved to the driver modules in the previous steps; use the driver class of your session (`UiAutomator2Driver`, `EspressoDriver`, `XCUITestDriver`, ...) to get them back. Calls that only existed on one platform no longer show up on drivers that do not serve them (for example `press_keycode` on the XCUITest driver or `touch_id` on the Android drivers).
- Removed from core, with their copies in `appium.drivers.uiautomator2`, `.espresso` and `.xcuitest` (only where the driver serves them): `appium.webdriver.extensions.android` (`Activities`, `Common`, `Display`, `Gsm`, `Network`, `Performance`, `Power`, `Sms`, `SystemBars`, `nativekey`), `appium.webdriver.extensions.{applications, clipboard, device_time, execute_mobile_command, hw_actions, keyboard, location, remote_fs, screen_record}`, and the constants `appium.webdriver.applicationstate.ApplicationState` (-> `<driver>.extensions.applicationstate`), `appium.webdriver.clipboard_content_type.ClipboardContentType` (-> `<driver>.extensions.clipboard_content_type`) and `appium.webdriver.connectiontype.ConnectionType` (-> `.extensions.connectiontype` of the two Android drivers).
- `appium.options.common` only keeps the W3C and base-driver capability mixins (`automationName`, `browserName`, `eventTimings`, `fullReset`, `newCommandTimeout`, `noReset`, `printPageSourceOnFindFailure`) plus `AppiumOptions` and `SupportsCapabilities`. The other 17 mixins were only used by the driver options, which have their own copies.
- `AppiumCommand` keeps only the base-driver command names (session, status, settings, contexts, log events, logs, orientation, element). The 45 constants that nothing referenced or that belong to a driver are removed.
- `WebElement.location_in_view` is deprecated (the route is driver-only and deprecated); use `element.rect` or `element.location`. `WebDriver.orientation` stays in core because the base driver still serves `/orientation`.
- Both architecture baselines are now empty: the import-linter contract has no `ignore_imports` and the platform-vocabulary test has no baseline entries and covers the whole core.

## Codemod
- `python -m tools.migrate_v6_to_v7 [--write] [--driver NAME] PATH...` rewrites most of the above (imports, `Remote` -> driver class, `AppiumBy.*` -> `*By`, plugin calls, renames) and reports what it cannot decide; see `tools/migrate_v6_to_v7/README.md`. It is a libcst script in this repository (dev dependency `libcst`), not part of the published wheel.

## Stability markers
- Every public module now defines `__all__`, so `from appium.<module> import *` only brings in the documented names (it used to bring in every imported name too). The list of public and private core modules is [public modules](../extending/public-modules.md); modules under `appium._internal` and `appium.webdriver.locator_converter` are private and may change without notice. Driver and plugin modules import only public core modules (import-linter contract).
- Private helpers that were only used by one driver moved into that driver (`extract_const_attributes` into the `gsm` and `network` extensions of the two Android drivers, `encode_file_to_base64` into the Flutter extension) and are gone from `appium._internal.helper`. The drivers log through `logging.getLogger(__name__)` (logger names `appium.drivers.<name>.extensions.<module>`) instead of the core logger.

## Packaging: one distribution per driver and plugin
- The repository is a uv workspace: the core `Appium-Python-Client` lives in `src/appium`, each driver or plugin in `drivers/<name>` / `plugins/<name>` with its own `pyproject.toml`, version, tag (`<name>-driver-v1.0.0`) and release. `appium`, `appium.drivers` and `appium.plugins` are namespace packages (PEP 420): the core wheel ships no `appium/__init__.py`.
- Extraction order was mac2, safari, gecko, chromium, wincore, flutter_integration, espresso, uiautomator2, xcuitest, then the plugins. A moved module is no longer in the core wheel: install `appium-python-client-<name>-driver` (or `-plugin`) next to the core. The import path does not change.
- Moved (all nine drivers and three plugins): `appium-python-client-mac2-driver` (`appium.drivers.mac2`), `appium-python-client-safari-driver` (`appium.drivers.safari`), `appium-python-client-gecko-driver` (`appium.drivers.gecko`), `appium-python-client-chromium-driver` (`appium.drivers.chromium`), `appium-python-client-wincore-driver` (`appium.drivers.wincore`), `appium-python-client-flutter-integration-driver` (`appium.drivers.flutter_integration`), `appium-python-client-espresso-driver` (`appium.drivers.espresso`), `appium-python-client-uiautomator2-driver` (`appium.drivers.uiautomator2`), `appium-python-client-xcuitest-driver` (`appium.drivers.xcuitest`), and the plugins `appium-python-client-images-plugin`, `appium-python-client-execute-driver-plugin`, `appium-python-client-storage-plugin` (`appium.plugins.*`; the storage plugin declares `websocket-client` itself).
- Modules pin the core as `appium-python-client>=7.0.0b0,<8` during the beta. `script/check_modules.py` keeps every module `pyproject.toml` equal to `script/module-template`, and `script/check_wheels.py` fails when two wheels ship the same file.
- Type information: the core ships `appium/py.typed` (it covers `appium.version`, which sits directly in the namespace) and one in each of its sub-packages; each module ships `py.typed` in its own `appium/drivers/<name>` or `appium/plugins/<name>` package.
- Extras: `pip install "Appium-Python-Client[uiautomator2]"` installs the core and that module (extras: `chromium`, `espresso`, `flutter-integration`, `gecko`, `mac2`, `safari`, `uiautomator2`, `wincore`, `xcuitest`, `execute-driver`, `images`, `storage`), and `Appium-Python-Client[all]` installs all twelve. This is the one-line swap for code that used 6.x and expects every driver to be there. The module ranges are `>=1.0.0b0,<2` during the beta.
