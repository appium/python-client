# XCUITest Driver

Automates native iOS and tvOS apps, WebViews and Safari on simulators and real devices through Apple XCUITest and WebDriverAgent. It is the client of the [Appium XCUITest driver](https://appium.github.io/appium-xcuitest-driver); the system requirements and the provisioning of real devices are in its [documentation](https://appium.github.io/appium-xcuitest-driver/latest/getting-started/system-requirements/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-xcuitest-driver` (extra `xcuitest`) |
| Import package | `appium.drivers.xcuitest` |
| Driver class | [`XCUITestDriver`][appium.drivers.xcuitest.driver.XCUITestDriver] |
| Options class | [`XCUITestOptions`][appium.drivers.xcuitest.options.base.XCUITestOptions] |
| Locators | [`XCUITestBy`][appium.drivers.xcuitest.by.XCUITestBy], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `XCUITest` |
| Platform | iOS and tvOS (`platformName` is `iOS`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[xcuitest]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-xcuitest-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install xcuitest` (macOS with Xcode).

## Start a Session

The options set `platformName` and `automationName` when you do not. A simulator is chosen by `device_name` and `platform_version`, a real device by `udid`.

```python
--8<-- "xcuitest.py:session"
```

## Options

[`XCUITestOptions`][appium.drivers.xcuitest.options.base.XCUITestOptions] has a property for every capability of the driver, named after it. What each does is in the [capabilities reference](https://appium.github.io/appium-xcuitest-driver/latest/reference/capabilities/) of the server driver; a capability without a property goes through `options.set_capability(name, value)`.

Safari is automated by this driver too: start the session on the Safari bundle id.

```python
--8<-- "xcuitest.py:safari"
```

## Find Elements

[`XCUITestBy`][appium.drivers.xcuitest.by.XCUITestBy] adds the iOS strategies to the ones of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy].

| Locator | Strategy | Notes |
|---|---|---|
| `AppiumBy.ACCESSIBILITY_ID`, `ID`, `CLASS_NAME` | `accessibility id`, `id`, `class name` | The fastest ones |
| `XCUITestBy.IOS_PREDICATE` | `-ios predicate string` | An `NSPredicate` on the attributes of one element |
| `XCUITestBy.IOS_CLASS_CHAIN` | `-ios class chain` | Steps through the tree, with predicates; see the [class chain reference](https://appium.github.io/appium-xcuitest-driver/latest/reference/ios-class-chain/) |
| `AppiumBy.XPATH` | `xpath` | The slowest; use it when nothing else fits |

```python
--8<-- "xcuitest.py:locators"
```

## Commands

The driver class mixes in the commands the server driver serves. Each group is a class in `appium.drivers.xcuitest.extensions`; the methods are in the [API reference](../api/drivers-xcuitest.md).

| Group | Methods |
|---|---|
| `Applications` | `install_app`, `remove_app`, `is_app_installed`, `activate_app`, `terminate_app`, `background_app`, `query_app_state`, `app_strings` |
| `Clipboard` | `get_clipboard`, `set_clipboard`, `get_clipboard_text`, `set_clipboard_text` |
| `DeviceTime` | `device_time`, `get_device_time` |
| `ExecuteMobileCommand` | `press_button`, `battery_info` |
| `HardwareActions` | `lock`, `unlock`, `is_locked`, `shake`, `touch_id`, `toggle_touch_id_enrollment` |
| `Keyboard` | `hide_keyboard`, `is_keyboard_shown` |
| `Location` | `location`, `set_location` |
| `RemoteFS` | `push_file`, `pull_file`, `pull_folder` |
| `ScreenRecord` | `start_recording_screen`, `stop_recording_screen` |

Settings, contexts, logs and W3C actions come from [`WebDriver`][appium.webdriver.webdriver.WebDriver]. A command without a method goes through `driver.execute_script('mobile: ...', {...})`; the names and parameters are in the [execute methods reference](https://appium.github.io/appium-xcuitest-driver/latest/reference/execute-methods/).

### Manage Apps



```python
--8<-- "xcuitest.py:apps"
```

### Control the Device



```python
--8<-- "xcuitest.py:device"
```

### Gestures and Other `mobile:` Commands

Gestures such as swipe, scroll and pinch have no method; use the `mobile:` commands.

```python
--8<-- "xcuitest.py:mobile"
```

## Requirements and Known Limitations

- Simulators and Xcode need macOS. Real devices need a provisioning profile for WebDriverAgent: see the [provisioning guide](https://appium.github.io/appium-xcuitest-driver/latest/getting-started/provisioning-profile/).
- `safari_socket_chunk_size` is deprecated: driver 13 removed `safariSocketChunkSize`, and it only has an effect with Appium 3.
- Eight capabilities that the driver no longer supports are gone from `XCUITestOptions`; see the migration page.

!!! note "Coming from v6"
    The iOS commands that were on `webdriver.Remote` are on `XCUITestDriver`, and `AppiumBy.IOS_PREDICATE` and `IOS_CLASS_CHAIN` are on `XCUITestBy`. `XCUITestOptions` dropped `launch_with_idb`, `simple_is_visible_check`, `include_device_caps_to_session_info`, `webkit_response_timeout`, `app_install_strategy`, `calendar_access_authorized`, `use_simple_build_test` and `wait_for_quiescence`. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Safari driver](safari.md)
- [Mac2 driver](mac2.md)
- [XCUITest driver documentation](https://appium.github.io/appium-xcuitest-driver)
