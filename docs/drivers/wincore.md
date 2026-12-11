# WinCore Driver

Automates Windows desktop apps through UI Automation. It is the client of the [Appium WinCore driver](https://appium.github.io/appium-wincore-driver), the successor of the Windows driver; the setup is in its [getting started guide](https://appium.github.io/appium-wincore-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-wincore-driver` (extra `wincore`) |
| Import package | `appium.drivers.wincore` |
| Driver class | [`WincoreDriver`][appium.drivers.wincore.driver.WincoreDriver] |
| Options class | [`WincoreOptions`][appium.drivers.wincore.options.base.WincoreOptions] |
| Locators | [`WincoreBy`][appium.drivers.wincore.by.WincoreBy], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `Wincore` |
| Platform | Windows (`platformName` is `windows`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[wincore]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-wincore-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm appium-wincore-driver`.

## Start a Session

`app` is the path of an executable or the application user model id of a Store app.

```python
--8<-- "wincore.py:session"
```

## Options

[`WincoreOptions`][appium.drivers.wincore.options.base.WincoreOptions] has a property for every capability of the driver (`app`, `app_arguments`, `app_top_level_window`, `app_working_dir`, `wait_for_app_launch`, ...). What each does is in the [capabilities reference](https://appium.github.io/appium-wincore-driver/latest/reference/capabilities/) of the server driver.

## Find Elements

[`WincoreBy`][appium.drivers.wincore.by.WincoreBy] adds `WINDOWS_UI_AUTOMATION` (`-windows uiautomation`), which takes a UI Automation condition such as `new PropertyCondition(AutomationElement.NameProperty, 'OK')`, to the standard locators of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy]. The [locator strategies reference](https://appium.github.io/appium-wincore-driver/latest/reference/locator-strategies/) of the server driver describes the condition.

```python
--8<-- "wincore.py:locators"
```

## Commands

`WincoreDriver` has no commands of its own beyond [`WebDriver`][appium.webdriver.webdriver.WebDriver]. The Windows commands go through `driver.execute_script('windows: ...', {...})`; see the [execute methods reference](https://appium.github.io/appium-wincore-driver/latest/reference/execute-methods/).

## Requirements and Known Limitations

- The Windows driver (`WindowsOptions`, WinAppDriver) was removed from the client with no replacement; use WinCore, which is [migration-compatible](https://appium.github.io/appium-wincore-driver/latest/guides/migration-from-appium-windows-driver/).
- The server must run on Windows.

!!! note "Coming from v6"
    `appium.options.windows.WincoreOptions` is `appium.drivers.wincore.WincoreOptions`, `WincoreDriver` is new, and `appium.options.windows.WindowsOptions` is removed. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [WinCore driver documentation](https://appium.github.io/appium-wincore-driver)
