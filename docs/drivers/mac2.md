# Mac2 Driver

Automates native macOS apps through Apple XCTest and WebDriverAgentMac. It is the client of the [Appium Mac2 driver](https://appium.github.io/appium-mac2-driver); the setup, including the Accessibility permission, is in its [getting started guide](https://appium.github.io/appium-mac2-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-mac2-driver` (extra `mac2`) |
| Import package | `appium.drivers.mac2` |
| Driver class | [`Mac2Driver`][appium.drivers.mac2.driver.Mac2Driver] |
| Options class | [`Mac2Options`][appium.drivers.mac2.options.base.Mac2Options] |
| Locators | [`Mac2By`][appium.drivers.mac2.by.Mac2By], [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| `automationName` | `Mac2` |
| Platform | macOS (`platformName` is `Mac`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[mac2]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-mac2-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm appium-mac2-driver` (macOS with Xcode).

## Start a Session

Without a `bundle_id` the session starts on Finder (`com.apple.finder`). The first session builds WebDriverAgentMac, which takes minutes: raise `server_startup_timeout` (a `timedelta` or milliseconds) if it times out.

```python
--8<-- "mac2.py:session"
```

## Options

[`Mac2Options`][appium.drivers.mac2.options.base.Mac2Options] has a property for every capability of the driver (`bundle_id`, `arguments`, `environment`, `prerun`, `postrun`, `server_startup_timeout`, `system_port`, ...). What each does is in the [capabilities reference](https://appium.github.io/appium-mac2-driver/latest/reference/capabilities/) of the server driver.

## Find Elements

[`Mac2By`][appium.drivers.mac2.by.Mac2By] adds the XCUITest strategies to the ones of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy]: `IOS_PREDICATE` (`-ios predicate string`) and `IOS_CLASS_CHAIN` (`-ios class chain`). The [locator strategies reference](https://appium.github.io/appium-mac2-driver/latest/reference/locator-strategies/) of the server driver describes them.

```python
--8<-- "mac2.py:locators"
```

## Commands

`Mac2Driver` has the screen recording (`start_recording_screen`, `stop_recording_screen`) on top of [`WebDriver`][appium.webdriver.webdriver.WebDriver]. Everything else is a `macos:` command through `driver.execute_script('macos: ...', {...})`; the names and parameters are in the [execute methods reference](https://appium.github.io/appium-mac2-driver/latest/reference/execute-methods/).

### `macos:` Commands



```python
--8<-- "mac2.py:mobile"
```

## Requirements and Known Limitations

- The driver needs the Accessibility permission for Xcode Helper: see the [permission guide](https://appium.github.io/appium-mac2-driver/latest/guides/accessibility-permission/).
- The app under test is started and stopped by the driver: see the [app under test guide](https://appium.github.io/appium-mac2-driver/latest/guides/app-under-test/).

!!! note "Coming from v6"
    `appium.options.mac.Mac2Options` is `appium.drivers.mac2.Mac2Options`, and `Mac2Driver` replaces `webdriver.Remote` for Mac2 sessions. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [XCUITest driver](xcuitest.md)
- [Mac2 driver documentation](https://appium.github.io/appium-mac2-driver)
