# UiAutomator2 Driver

Automates native Android apps, WebViews and mobile browsers on emulators and real devices. It is the client of the [Appium UiAutomator2 driver](https://appium.github.io/appium-uiautomator2-driver/); the prerequisites (JDK, Android SDK, Appium server) are in its [getting started guide](https://appium.github.io/appium-uiautomator2-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-uiautomator2-driver` (extra `uiautomator2`) |
| Import package | `appium.drivers.uiautomator2` |
| Driver class | [`UiAutomator2Driver`][appium.drivers.uiautomator2.driver.UiAutomator2Driver] |
| Options class | [`UiAutomator2Options`][appium.drivers.uiautomator2.options.base.UiAutomator2Options] |
| Locators | [`UiAutomator2By`][appium.drivers.uiautomator2.by.UiAutomator2By], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `UIAutomator2` |
| Platform | Android (`platformName` is `Android`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[uiautomator2]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-uiautomator2-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install uiautomator2`.

## Start a Session

The options set `platformName` and `automationName` when you do not. Pass the server address and the options to the driver class and always quit the session, so that the device is released.

```python
--8<-- "uiautomator2.py:session"
```

## Options

[`UiAutomator2Options`][appium.drivers.uiautomator2.options.base.UiAutomator2Options] has a property for every capability of the driver, named after it (`app`, `app_package`, `auto_grant_permissions`, ...). What each capability does and the values it takes are in the [capabilities reference](https://appium.github.io/appium-uiautomator2-driver/latest/reference/capabilities/) of the server driver. A capability without a property goes through `options.set_capability(name, value)`, a dictionary through `options.load_capabilities({...})`.

To automate a browser, set `browser_name` and leave `app` out.

```python
--8<-- "uiautomator2.py:browser"
```

## Find Elements

[`UiAutomator2By`][appium.drivers.uiautomator2.by.UiAutomator2By] adds the strategies that only this driver has to the locators of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (`ACCESSIBILITY_ID`, `ID`, `CLASS_NAME`, `XPATH`, ...), which it extends.

| Locator | Strategy | Notes |
|---|---|---|
| `AppiumBy.ACCESSIBILITY_ID`, `ID`, `CLASS_NAME` | `accessibility id`, `id`, `class name` | The fastest ones. An `id` without a package prefix gets the one of the app under test |
| `UiAutomator2By.ANDROID_PREDICATE` | `-android predicate string` | Conditions on the attributes of one element (driver 10.2.0+) |
| `UiAutomator2By.ANDROID_CLASS_CHAIN` | `-android class chain` | Steps through parents, children and siblings, with predicates (driver 10.1.0+) |
| `AppiumBy.XPATH` | `xpath` | The slowest; use it when nothing else fits |
| `UiAutomator2By.ANDROID_UIAUTOMATOR` | `-android uiautomator` | Deprecated: Google is going to remove `UiSelector` |

The strategies are described in the [locator strategies reference](https://appium.github.io/appium-uiautomator2-driver/latest/reference/locator-strategies/) of the server driver.

```python
--8<-- "uiautomator2.py:locators"
```

## Commands

The driver class mixes in the device commands the server driver serves. Each group is a class in
`appium.drivers.uiautomator2.extensions`; the methods are in the [API reference](../api/drivers-uiautomator2.md).

| Group | Methods |
|---|---|
| `Activities` | `current_activity`, `wait_activity` |
| `Applications` | `install_app`, `remove_app`, `is_app_installed`, `activate_app`, `terminate_app`, `background_app`, `query_app_state`, `app_strings` |
| `Clipboard` | `get_clipboard`, `set_clipboard`, `get_clipboard_text`, `set_clipboard_text` |
| `Common` | `current_package`, `open_notifications` (UiAutomator2 only) |
| `DeviceTime` | `device_time`, `get_device_time` |
| `Display` | `get_display_density` |
| `Gsm, Sms, Power` | `make_gsm_call`, `set_gsm_signal`, `set_gsm_voice`, `send_sms`, `set_power_capacity`, `set_power_ac` (emulators only) |
| `HardwareActions` | `lock`, `unlock`, `is_locked`, `shake`, `finger_print` |
| `Keyboard` | `hide_keyboard`, `is_keyboard_shown`, `press_keycode`, `long_press_keycode`, `keyevent` |
| `Location` | `location`, `set_location`, `toggle_location_services` |
| `Network` | `network_connection`, `set_network_connection`, `toggle_wifi`, `set_network_speed` |
| `Performance` | `get_performance_data`, `get_performance_data_types` |
| `RemoteFS` | `push_file`, `pull_file`, `pull_folder` |
| `ScreenRecord` | `start_recording_screen`, `stop_recording_screen` |
| `SystemBars` | `get_system_bars` |
| `ExecuteMobileCommand` | `battery_info` |

Everything every session supports (settings, contexts, logs, log events, W3C actions, `orientation`, `add_commands`) comes from
[`WebDriver`][appium.webdriver.webdriver.WebDriver]. A command that has no method goes through `driver.execute_script('mobile: ...', {...})`;
the names and parameters are in the execute methods reference of the server driver.

### Manage Apps

`query_app_state` returns the state as `ApplicationState` (`NOT_INSTALLED`, `NOT_RUNNING`, `RUNNING_IN_BACKGROUND_SUSPENDED`, `RUNNING_IN_BACKGROUND`, `RUNNING_IN_FOREGROUND`).

```python
--8<-- "uiautomator2.py:apps"
```

### Push and Pull Files



```python
--8<-- "uiautomator2.py:files"
```

### Press Keys and Handle the Keyboard



```python
--8<-- "uiautomator2.py:keyboard"
```

### Gestures and Other `mobile:` Commands

Gestures and the commands that have no method go through `execute_script`. Their names and parameters are in the [execute methods reference](https://appium.github.io/appium-uiautomator2-driver/latest/reference/execute-methods/) of the server driver.

```python
--8<-- "uiautomator2.py:mobile"
```

### Settings

Settings change the behaviour of a running session. `update_settings` and `get_settings` are on every driver; the settings of this driver are in the [settings reference](https://appium.github.io/appium-uiautomator2-driver/latest/reference/settings/).

```python
--8<-- "uiautomator2.py:settings"
```

## Requirements and Known Limitations

- The host needs a JDK and the Android SDK (`ANDROID_HOME`); the versions of the server driver and of Appium that go together are in its [getting started guide](https://appium.github.io/appium-uiautomator2-driver/latest/getting-started/).
- `ANDROID_UIAUTOMATOR` (`UiSelector`) is deprecated in the client, because Google is going to remove it from UiAutomator. Prefer the predicate and the class chain.
- `Gsm`, `Sms` and `Power` work on emulators only.

!!! note "Coming from v6"
    The Android commands that were on `webdriver.Remote` are on `UiAutomator2Driver` now, and `AppiumBy.ANDROID_UIAUTOMATOR`, `ANDROID_PREDICATE` and `ANDROID_CLASS_CHAIN` are on `UiAutomator2By`. `UiAutomator2Options` has no `skip_log_capture` any more (use `skip_logcat_capture`) and `remote_adb_host` is deprecated. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Espresso driver](espresso.md)
- [Flutter Integration driver](flutter-integration.md), which runs this driver inside
- [Connection](../concepts/connection.md), [First session](../getting-started/first-session.md)
- [UiAutomator2 driver documentation](https://appium.github.io/appium-uiautomator2-driver/)
