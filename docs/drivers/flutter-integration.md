# Flutter Integration Driver

Automates Flutter apps by talking to the Flutter engine, on Android and on iOS with one class. It is the client of the [Appium Flutter Integration driver](https://github.com/AppiumTestDistribution/appium-flutter-integration-driver), which runs the UiAutomator2 or the XCUITest driver next to the Flutter server of the app.

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-flutter-integration-driver` (extra `flutter-integration`) |
| Import package | `appium.drivers.flutter_integration` |
| Driver class | [`FlutterIntegrationDriver`][appium.drivers.flutter_integration.driver.FlutterIntegrationDriver] |
| Options class | [`FlutterOptions`][appium.drivers.flutter_integration.options.base.FlutterOptions] |
| Locators | [`FlutterBy`][appium.drivers.flutter_integration.by.FlutterBy], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `FlutterIntegration` |
| Platform | Android and iOS Flutter apps (`platformName` is set by you) |

## Installation

```shell
pip install "Appium-Python-Client[flutter-integration]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-flutter-integration-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm appium-flutter-integration-driver`; it requires Appium 3.

## Start a Session

The capabilities of the underlying Android or iOS driver (`platformName`, `deviceName`, `app`, ...) go through `load_capabilities`; the options class adds the Flutter ones.

```python
--8<-- "flutter_integration.py:session"
```

## Options

[`FlutterOptions`][appium.drivers.flutter_integration.options.base.FlutterOptions] has `flutter_system_port`, `flutter_server_launch_timeout`, `flutter_element_wait_timeout` and `flutter_enable_mock_camera`. The other capabilities are the ones of the driver that runs underneath.

## Find Elements

[`FlutterBy`][appium.drivers.flutter_integration.by.FlutterBy] has the Flutter strategies; [`FlutterFinder`][appium.drivers.flutter_integration.extensions.flutter_finder.FlutterFinder] builds the same finders for the Flutter commands.

| Locator | Strategy |
|---|---|
| `FlutterBy.FLUTTER_INTEGRATION_KEY` | `-flutter key` |
| `FlutterBy.FLUTTER_INTEGRATION_TEXT` | `-flutter text` |
| `FlutterBy.FLUTTER_INTEGRATION_TEXT_CONTAINING` | `-flutter text containing` |
| `FlutterBy.FLUTTER_INTEGRATION_TYPE` | `-flutter type` |
| `FlutterBy.FLUTTER_INTEGRATION_SEMANTICS_LABEL` | `-flutter semantics label` |

```python
--8<-- "flutter_integration.py:locators"
```

## Commands

[`FlutterCommand`][appium.drivers.flutter_integration.extensions.flutter_commands.FlutterCommand] wraps a driver and has the Flutter commands: `wait_for_visible`, `wait_for_invisible`, `perform_double_click`, `perform_long_press`, `perform_drag_and_drop`, `scroll_till_visible`, `inject_mock_image`, `activate_injected_image`, `get_render_tree` and `execute_flutter_command` for the others.

### Flutter Commands



```python
--8<-- "flutter_integration.py:commands"
```

### Native Commands

The driver runs the UiAutomator2 or the XCUITest driver next to the Flutter server, and the server forwards the commands it does not handle to it. [`unwrap`][appium.drivers.flutter_integration.driver.FlutterIntegrationDriver.unwrap] returns a driver of that platform for the **same session**, so you can call its commands, such as installing an app:

```python
--8<-- "flutter_integration.py:native"
```

The platform driver module has to be installed (extra `uiautomator2` or `xcuitest`). The returned driver shares the command executor, so it uses the same HTTP client and configuration. It does not own the session: its `quit()` raises, quit the Flutter driver instead. Every call creates a new instance.

## Requirements and Known Limitations

- The driver requires Appium 3 (the Flutter Integration driver 2.x does not support Appium 4 yet).
- The app has to include the Flutter server of the driver: see its documentation.

!!! note "Coming from v6"
    `appium.options.flutter_integration.FlutterOptions` is `appium.drivers.flutter_integration.FlutterOptions`, `FlutterCommand`, `FlutterFinder` and `ScrollDirection` moved to `appium.drivers.flutter_integration.extensions`, and `AppiumBy.FLUTTER_INTEGRATION_*` are on `FlutterBy`. `FlutterIntegrationDriver` is new. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [UiAutomator2 driver](uiautomator2.md), [XCUITest driver](xcuitest.md), which it runs underneath
- [Flutter Integration driver documentation](https://github.com/AppiumTestDistribution/appium-flutter-integration-driver)
