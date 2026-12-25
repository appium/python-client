# First session

The Appium Python Client is fully compliant with the WebDriver Protocol
including several helpers to make mobile testing in Python easier.

To use the Appium commands, instead of including the Selenium `webdriver` module in your test code,
use that from Appium instead.

```python
from appium import webdriver
```

From there much of your test code will work with no change.

As a base for the following code examples, the following set up the [UnitTest](https://docs.python.org/3/library/unittest.html)
environment:

```python
--8<-- "first_session.py:pytest"
```

With the WinCore driver, use `WincoreBy.WINDOWS_UI_AUTOMATION` (`from appium.drivers.wincore import WincoreBy`) to find Windows elements by a UI Automation condition.

## Core Only: Any Appium Driver

The core `Appium-Python-Client` alone, with no driver extra, can run a session with **any** Appium driver, because the session
is created by the server from the capabilities. Use the generic `webdriver.Remote` with
[`AppiumOptions`][appium.options.common.base.AppiumOptions]:

```python
--8<-- "core_only.py:core-only"
```

This is enough for a driver that has no client class (for example a third-party one). Compared with the
[driver classes](../drivers/index.md), the generic driver has no:

| Generic (core only) | With the driver extra |
|---|---|
| `AppiumOptions` and `appium:`-prefixed capabilities | The typed options class, for example `UiAutomator2Options` |
| `AppiumBy` locators and `AppiumBy.of('<strategy>')` | The `*By` class of the driver, for example `UiAutomator2By` |
| `driver.execute_script('mobile: ...', {...})` | The same commands as methods, for example `driver.activate_app()` |

Sessions, capabilities, status, settings, contexts, logs, W3C actions and [extensions](../extending/driver-client.md) are
in the core and work the same way. See [Installation](installation.md) to add a driver extra.

## Available `options`

Appium Python Client has a common options class named [`AppiumOptions`][appium.options.common.base.AppiumOptions] but the available commands are minimal.
It does not have driver/automationName specific commands unless adding commands with `add_command` method.

Available options for each automation name below will help to check what options are already defined.
Please use proper options for your automaiton usage.

`automationName` | Package path
|:---|:-----|
any | [`AppiumOptions`][appium.options.common.base.AppiumOptions]
`uiautomator2` | [`appium.drivers.uiautomator2.UiAutomator2Options`][appium.drivers.uiautomator2.options.base.UiAutomator2Options]
`espresso` | [`appium.drivers.espresso.EspressoOptions`][appium.drivers.espresso.options.base.EspressoOptions]
`xcuitest` | [`appium.drivers.xcuitest.XCUITestOptions`][appium.drivers.xcuitest.options.base.XCUITestOptions]
`safari` | [`appium.drivers.safari.SafariOptions`][appium.drivers.safari.options.base.SafariOptions]
`mac2` | [`appium.drivers.mac2.Mac2Options`][appium.drivers.mac2.options.base.Mac2Options]
`linux` | [`appium.drivers.linux.LinuxOptions`][appium.drivers.linux.options.base.LinuxOptions]
`wincore` | [`appium.drivers.wincore.WincoreOptions`][appium.drivers.wincore.options.base.WincoreOptions]
`gecko` | [`appium.drivers.gecko.GeckoOptions`][appium.drivers.gecko.options.base.GeckoOptions]
`chromium` | [`appium.drivers.chromium.ChromiumOptions`][appium.drivers.chromium.options.base.ChromiumOptions]
`flutterintegration` | [`appium.drivers.flutter_integration.FlutterOptions`][appium.drivers.flutter_integration.options.base.FlutterOptions]
