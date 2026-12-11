# Safari Driver

Automates the Safari browser on macOS, iOS and iPadOS. It is the client of the [Appium Safari driver](https://appium.github.io/appium-safari-driver), which proxies Apple's `safaridriver`; the setup is in its [getting started guide](https://appium.github.io/appium-safari-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-safari-driver` (extra `safari`) |
| Import package | `appium.drivers.safari` |
| Driver class | [`SafariDriver`][appium.drivers.safari.driver.SafariDriver] |
| Options class | [`SafariOptions`][appium.drivers.safari.options.base.SafariOptions] |
| Locators | [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (the standard W3C strategies) |
| `automationName` | `Safari` |
| Platform | iOS by default (`platformName` is `iOS`); set `mac` for Safari on macOS |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[safari]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-safari-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm appium-safari-driver`, and `sudo safaridriver --enable` once for Safari on macOS.

## Start a Session

Safari on macOS:

```python
--8<-- "safari.py:session"
```

Safari on an iOS simulator:

```python
--8<-- "safari.py:simulator"
```

## Options

[`SafariOptions`][appium.drivers.safari.options.base.SafariOptions] defaults `platformName` to `iOS`, which is what the driver falls back to; set `platform_name = 'mac'` for the desktop. It has the properties of the driver (`use_simulator`, `device_name`, `platform_version`, `device_udid`, `automatic_inspection`, `automatic_profiling`, ...).

## Find Elements

The driver has no strategies beyond the W3C ones, so there is no `SafariBy`: use [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (`CSS_SELECTOR`, `XPATH`, `ID`, ...).

## Commands

`SafariDriver` has the screen recording (`start_recording_screen`, `stop_recording_screen`) on top of [`WebDriver`][appium.webdriver.webdriver.WebDriver].

### Record the Screen

Both methods are on the driver; `stop_recording_screen` returns the video Base64-encoded.

```python
--8<-- "safari.py:recording"
```

## Requirements and Known Limitations

- Remote automation has to be enabled in Safari (`safaridriver --enable` on macOS, the Develop menu on a real iOS device).

!!! note "Coming from v6"
    `appium.options.ios.SafariOptions` is `appium.drivers.safari.SafariOptions` and `SafariDriver` is new. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [XCUITest driver](xcuitest.md), which can automate Safari on iOS as an app
- [Safari driver documentation](https://appium.github.io/appium-safari-driver)
