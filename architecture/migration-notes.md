# v6 to v7 migration notes (collected per PR; the guide and codemod are built from this)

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
