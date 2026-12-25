# Linux Driver

Automates native and hybrid Linux desktop apps (GTK, Qt, Electron) through AT-SPI2, on GNOME and KDE, Wayland and X11. It is the client of the [Appium Linux driver](https://appium.github.io/appium-linux-driver); the setup is in its [getting started guide](https://appium.github.io/appium-linux-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-linux-driver` (extra `linux`) |
| Import package | `appium.drivers.linux` |
| Driver class | [`LinuxDriver`][appium.drivers.linux.driver.LinuxDriver] |
| Options class | [`LinuxOptions`][appium.drivers.linux.options.base.LinuxOptions] |
| Locators | [`LinuxBy`][appium.drivers.linux.by.LinuxBy], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `Linux` |
| Platform | Linux (`platformName` is `linux`) |

## Installation

```shell
pip install "Appium-Python-Client[linux]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-linux-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm @appium/linux-driver`, then `appium driver doctor linux`.

## Start a Session

`app_path` is an executable, given as a path or a name on the `PATH` of the server.

```python
--8<-- "linux.py:linux_import"
--8<-- "linux.py:appiumby_import"

--8<-- "linux.py:session"
```

## Options

[`LinuxOptions`][appium.drivers.linux.options.base.LinuxOptions] has a property for every capability of the driver (`app_path`, `arguments`, `environment`, `process_id`, `launch_timeout`, `webview_enabled`, ...). What each does is in the [capabilities reference](https://appium.github.io/appium-linux-driver/latest/reference/capabilities/) of the server driver.

## Find Elements

[`LinuxBy`][appium.drivers.linux.by.LinuxBy] adds `LINUX_PREDICATE` (`-linux predicate string`) and `LINUX_CLASS_CHAIN` (`-linux class chain`) to the standard locators of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy]. The [locator strategies reference](https://appium.github.io/appium-linux-driver/latest/reference/locator-strategies/) of the server driver describes them.

`AppiumBy.ACCESSIBILITY_ID` matches the widget id (such as `calc_7_button`), which GTK reports only since 4.22; an element without an id is matched by its name.

```python
--8<-- "linux.py:linux_import"
--8<-- "linux.py:appiumby_import"

--8<-- "linux.py:locators"
```

## Commands

`LinuxDriver` has a method for every `linux:` command of the server driver. The [execute methods reference](https://appium.github.io/appium-linux-driver/latest/reference/execute-methods/) says what each needs and returns.

| Area | Methods |
|---|---|
| Applications | `launch_app`, `activate_app`, `terminate_app`, `query_app_state`, `list_applications` |
| Clipboard (text) | `set_clipboard_text`, `get_clipboard_text` |
| Mouse wheel | `scroll_by` |
| Displays and screenshots | `list_displays`, `get_display_screenshots`, `get_window_screenshot_as_png` |
| Screen stream | `start_media_stream`, `stop_media_stream`, `get_media_stream_capabilities` |
| Web views | `get_context_details` |

An app is named by its executable (`app_path`) or by `process_id`; [`ApplicationState`][appium.drivers.linux.extensions.applicationstate.ApplicationState] holds the values of its state.

```python
--8<-- "linux.py:state_import"
--8<-- "linux.py:applications"
```

```python
--8<-- "linux.py:appiumby_import"

--8<-- "linux.py:input_and_screen"
```

The frames of a screen stream come as `appium:mediaStream.*` BiDi events; the client only starts and stops it.

Every command is also available through `execute_script`. The one [setting](https://appium.github.io/appium-linux-driver/latest/reference/settings/) of the driver goes through `update_settings`; [`LinuxSetting`][appium.drivers.linux.settings.LinuxSetting] holds its name:

```python
--8<-- "linux.py:linux_import"
--8<-- "linux.py:execute_methods"
```

## Requirements and Known Limitations

- The server must run on Linux, inside the desktop (D-Bus) session that owns the applications; it needs Appium 4.1 or newer.
- Some features need a newer server driver: `get_media_stream_capabilities` and the `video` stream (with `codec`, `bitrate`, `batch_ms`) 1.1.0, its `audio` 1.2.0, the `elementsCacheOverflowPolicy` setting 1.4.0.
- Qt and Electron apps need extra settings to publish their accessibility tree: see [accessibility setup](https://appium.github.io/appium-linux-driver/latest/guides/accessibility-setup/).
- Input, window geometry, screenshots and the clipboard need the native helper of the driver: see [getting started](https://appium.github.io/appium-linux-driver/latest/getting-started/#native-helper).

## See Also

- [Linux driver documentation](https://appium.github.io/appium-linux-driver)
