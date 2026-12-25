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
| [Linux](linux.md) | Linux | `linux` | `appium.drivers.linux` |
| [Safari](safari.md) | macOS, iOS, iPadOS | `safari` | `appium.drivers.safari` |
| [Gecko](gecko.md) | Firefox on desktop and Android | `gecko` | `appium.drivers.gecko` |
| [Chromium](chromium.md) | Chrome, Edge and other Chromium browsers | `chromium` | `appium.drivers.chromium` |
| [Flutter Integration](flutter-integration.md) | Flutter apps on Android and iOS | `flutter-integration` | `appium.drivers.flutter_integration` |

The driver extra is optional: the core alone runs a session with any Appium driver, through the generic `appium.webdriver.Remote`
with [`AppiumOptions`][appium.options.common.base.AppiumOptions], `AppiumBy` locators and `mobile:` commands. Use it for a platform that
has no driver class; see [Core only](../getting-started/first-session.md#core-only-any-appium-driver).

The plugins are on the [plugins](../plugins/index.md) pages.
