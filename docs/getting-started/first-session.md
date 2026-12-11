# First session

The Appium Python Client is fully compliant with the WebDriver Protocol
including several helpers to make mobile testing in Python easier.

To use the new functionality now, and to use the superset of functions, instead of
including the Selenium `webdriver` module in your test code, use that from
Appium instead.

```python
from appium import webdriver
```

From there much of your test code will work with no change.

As a base for the following code examples, the following set up the [UnitTest](https://docs.python.org/3/library/unittest.html)
environment:

```python
--8 < --'first_session.py:pytest'
```

With the WinCore driver, use `WincoreBy.WINDOWS_UI_AUTOMATION` (`from appium.drivers.wincore import WincoreBy`) to find Windows elements by a UI Automation condition.

## Available `options`

Appium Python Client has a common options class named `AppiumOptions` but the available commands are minimal.
It does not have driver/automationName specific commands unless adding commands with `add_command` method.

Available options for each automation name below will help to check what options are already defined.
Please use proper options for your automaiton usage.

`automationName` | Package path
|:---|:-----|
any | `appium.options.common.base.AppiumOptions`
`uiautomator2` | `appium.drivers.uiautomator2.UiAutomator2Options`
`espresso` | `appium.drivers.espresso.EspressoOptions`
`xcuitest` | `appium.drivers.xcuitest.XCUITestOptions`
`safari` | `appium.drivers.safari.SafariOptions`
`mac2` | `appium.drivers.mac2.Mac2Options`
`wincore` | `appium.drivers.wincore.WincoreOptions`
`gecko` | `appium.drivers.gecko.GeckoOptions`
`chromium` | `appium.drivers.chromium.ChromiumOptions`
`flutterintegration` | `appium.drivers.flutter_integration.FlutterOptions`
