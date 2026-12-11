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
