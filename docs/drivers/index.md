# Drivers

One page per Appium driver the client has a driver class for. Every driver is its own distribution, installed with an extra of the
core (`pip install "Appium-Python-Client[<extra>]"`), and has the same shape: a driver class, an options class and, when the driver
has strategies of its own, a locator class.

| Driver | Platform | Extra | Import package |
|---|---|---|---|
| [UiAutomator2](uiautomator2.md) | Android | `uiautomator2` | `appium.drivers.uiautomator2` |
| [Espresso](espresso.md) | Android | `espresso` | `appium.drivers.espresso` |
| [XCUITest](xcuitest.md) | iOS, tvOS | `xcuitest` | `appium.drivers.xcuitest` |
| [Mac2](mac2.md) | macOS | `mac2` | `appium.drivers.mac2` |
| [WinCore](wincore.md) | Windows | `wincore` | `appium.drivers.wincore` |
| [Safari](safari.md) | macOS, iOS, iPadOS | `safari` | `appium.drivers.safari` |
| [Gecko](gecko.md) | Firefox on desktop and Android | `gecko` | `appium.drivers.gecko` |
| [Chromium](chromium.md) | Chrome, Edge and other Chromium browsers | `chromium` | `appium.drivers.chromium` |
| [Flutter Integration](flutter-integration.md) | Flutter apps on Android and iOS | `flutter-integration` | `appium.drivers.flutter_integration` |

For a platform that has no driver class, use the generic `appium.webdriver.Remote` with
[`AppiumOptions`][appium.options.common.base.AppiumOptions] and the capabilities you need: any Appium driver works with it.

The plugins are on the [plugins](../plugins/index.md) pages.
