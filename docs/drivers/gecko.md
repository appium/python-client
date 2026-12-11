# Gecko Driver

Automates Firefox on desktop and Android through Mozilla's `geckodriver`. It is the client of the [Appium Gecko driver](https://appium.github.io/appium-geckodriver); the setup is in its [getting started guide](https://appium.github.io/appium-geckodriver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-gecko-driver` (extra `gecko`) |
| Import package | `appium.drivers.gecko` |
| Driver class | [`GeckoDriver`][appium.drivers.gecko.driver.GeckoDriver] |
| Options class | [`GeckoOptions`][appium.drivers.gecko.options.base.GeckoOptions] |
| Locators | [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (the standard W3C strategies) |
| `automationName` | `Gecko` |
| Platform | Linux, macOS, Windows and Android (set `platformName`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[gecko]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-gecko-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm appium-geckodriver`; Firefox and `geckodriver` have to be installed.

## Start a Session

Set `platform_name` to the platform of the browser. Firefox options go through `firefox_options` (`moz:firefoxOptions`), for example `{'args': ['-headless'], 'binary': '/path/to/firefox'}`.

```python
--8<-- "gecko.py:session"
```

## Options

[`GeckoOptions`][appium.drivers.gecko.options.base.GeckoOptions] has `firefox_options`, `marionette_port`, `system_port`, `verbosity` and `android_storage`. What each does is in the [capabilities reference](https://appium.github.io/appium-geckodriver/latest/reference/capabilities/) of the server driver. For Firefox on Android see the [Android guide](https://appium.github.io/appium-geckodriver/latest/guides/android/).

## Find Elements

The driver has no strategies beyond the W3C ones, so there is no `GeckoBy`: use [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (`CSS_SELECTOR`, `XPATH`, `ID`, ...).

## Requirements and Known Limitations

- The driver has no commands of its own: every command is the W3C one that [`WebDriver`][appium.webdriver.webdriver.WebDriver] sends, and the [endpoints reference](https://appium.github.io/appium-geckodriver/latest/reference/endpoints/) lists the ones geckodriver supports.

!!! note "Coming from v6"
    `appium.options.gecko.GeckoOptions` is `appium.drivers.gecko.GeckoOptions` and `GeckoDriver` is new. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Chromium driver](chromium.md)
- [Gecko driver documentation](https://appium.github.io/appium-geckodriver)
