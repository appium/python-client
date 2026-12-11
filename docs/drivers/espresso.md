# Espresso Driver

Automates native Android apps from inside the app process with Google Espresso, which makes it fast and stable for apps you can build with the test server. It is the client of the [Appium Espresso driver](https://appium.github.io/appium-espresso-driver/); the prerequisites are in its [getting started guide](https://appium.github.io/appium-espresso-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-espresso-driver` (extra `espresso`) |
| Import package | `appium.drivers.espresso` |
| Driver class | [`EspressoDriver`][appium.drivers.espresso.driver.EspressoDriver] |
| Options class | [`EspressoOptions`][appium.drivers.espresso.options.base.EspressoOptions] |
| Locators | [`EspressoBy`][appium.drivers.espresso.by.EspressoBy], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `Espresso` |
| Platform | Android (`platformName` is `Android`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[espresso]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-espresso-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install espresso`.

## Start a Session

The options set `platformName` and `automationName` when you do not. The first session of an app builds the Espresso server, which takes minutes: raise `espresso_server_launch_timeout` if it times out.

```python
--8<-- "espresso.py:session"
```

## Options

[`EspressoOptions`][appium.drivers.espresso.options.base.EspressoOptions] has a property for every capability of the driver, named after it. What each capability does is in the [capabilities reference](https://appium.github.io/appium-espresso-driver/latest/reference/capabilities/) of the server driver; a capability without a property goes through `options.set_capability(name, value)`.

## Find Elements

[`EspressoBy`][appium.drivers.espresso.by.EspressoBy] has the strategies of the Espresso driver; the standard ones of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] work as well.

| Locator | Strategy | Notes |
|---|---|---|
| `EspressoBy.ANDROID_VIEWTAG` | `-android viewtag` | The `tag` of a view |
| `EspressoBy.ANDROID_VIEW_MATCHER` | `-android viewmatcher` | A JSON description of a Hamcrest view matcher |
| `EspressoBy.ANDROID_DATA_MATCHER` | `-android datamatcher` | A JSON description of a Hamcrest data matcher, for `AdapterView` lists |
| `EspressoBy.ANDROID_TEXT` | `text` | The text of the element |

The [locator strategies reference](https://appium.github.io/appium-espresso-driver/latest/reference/locator-strategies/) and the [data matcher guide](https://appium.github.io/appium-espresso-driver/latest/guides/datamatcher-selector/) of the server driver describe the JSON.

```python
--8<-- "espresso.py:locators"
```

## Commands

The driver class mixes in the device commands the server driver serves. Each group is a class in
`appium.drivers.espresso.extensions`; the methods are in the [API reference](../api/drivers-espresso.md).

| Group | Methods |
|---|---|
| `Activities` | `current_activity`, `wait_activity` |
| `Applications` | `install_app`, `remove_app`, `is_app_installed`, `activate_app`, `terminate_app`, `background_app`, `query_app_state`, `app_strings` |
| `Clipboard` | `get_clipboard`, `set_clipboard`, `get_clipboard_text`, `set_clipboard_text` |
| `Common` | `current_package` |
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

Everything every session supports (settings, contexts, logs, log events, W3C actions, `orientation`, `add_commands`) comes from
[`WebDriver`][appium.webdriver.webdriver.WebDriver]. A command that has no method goes through `driver.execute_script('mobile: ...', {...})`;
the names and parameters are in the execute methods reference of the server driver.

### Manage Apps



```python
--8<-- "espresso.py:apps"
```

### Espresso `mobile:` Commands

The commands that only Espresso has (backdoor calls, Compose, ...) go through `execute_script`; see the [execute methods reference](https://appium.github.io/appium-espresso-driver/latest/reference/execute-methods/).

```python
--8<-- "espresso.py:mobile"
```

## Requirements and Known Limitations

- The host needs a JDK and the Android SDK, like UiAutomator2. The app has to be one the Espresso server can be built against; for Jetpack Compose see the [Compose guide](https://appium.github.io/appium-espresso-driver/latest/guides/compose/) of the server driver.
- `open_notifications` (UiAutomator2 only) and `battery_info` are not on `EspressoDriver`.
- `remote_adb_host` is deprecated in `EspressoOptions`, as in the server driver.

!!! note "Coming from v6"
    The Android commands that were on `webdriver.Remote` are on `EspressoDriver`, and `AppiumBy.ANDROID_VIEWTAG`, `ANDROID_DATA_MATCHER`, `ANDROID_VIEW_MATCHER` and `ANDROID_TEXT` are on `EspressoBy`. `EspressoOptions` lost `mjpeg_screenshot_url` and `skip_log_capture` (use `skip_logcat_capture`) and gained `disable_window_animation`, `skip_device_initialization` and `skip_server_installation`. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [UiAutomator2 driver](uiautomator2.md)
- [Espresso driver documentation](https://appium.github.io/appium-espresso-driver/)
