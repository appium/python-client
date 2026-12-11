# Chromium Driver

Automates Chrome, Microsoft Edge and other Chromium-based browsers through their `chromedriver`. It is the client of the [Appium Chromium driver](https://appium.github.io/appium-chromium-driver); the setup is in its [getting started guide](https://appium.github.io/appium-chromium-driver/latest/getting-started/).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-chromium-driver` (extra `chromium`) |
| Import package | `appium.drivers.chromium` |
| Driver class | [`ChromiumDriver`][appium.drivers.chromium.driver.ChromiumDriver] |
| Options class | [`ChromiumOptions`][appium.drivers.chromium.options.base.ChromiumOptions] |
| Locators | [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (the standard W3C strategies) |
| `automationName` | `Chromium` |
| Platform | Linux, macOS and Windows (set `platformName`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[chromium]"
```

The extra installs the core `Appium-Python-Client` and `appium-python-client-chromium-driver`; installing that distribution next to the core does the same. On the server side: `appium driver install --source=npm appium-chromium-driver`; the browser has to be installed, and the driver can download the matching `chromedriver` for it.

## Start a Session

The browser is chosen by `browser_name` (`chrome`, `msedge`), the platform by `platform_name`. Chrome options go through `chrome_options` (`goog:chromeOptions`) and Edge options through `edge_options` (`ms:edgeOptions`).

```python
--8<-- "chromium.py:session"
```

## Options

[`ChromiumOptions`][appium.drivers.chromium.options.base.ChromiumOptions] has `autodownload_enabled`, `chromedriver_port`, `executable`, `executable_dir`, `use_system_executable`, `disable_build_check`, `log_path`, `verbose` and the two vendor options. What each does is in the [capabilities reference](https://appium.github.io/appium-chromium-driver/latest/reference/capabilities/) of the server driver.

## Find Elements

The driver has no strategies beyond the W3C ones, so there is no `ChromiumBy`: use [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] (`CSS_SELECTOR`, `XPATH`, `ID`, ...).

## Requirements and Known Limitations

- The driver has no commands of its own: every command is the W3C one that [`WebDriver`][appium.webdriver.webdriver.WebDriver] sends.
- On Linux CI add `--no-sandbox` and `--disable-dev-shm-usage` to the Chrome arguments when Chrome runs as root or with a small `/dev/shm`.

!!! note "Coming from v6"
    `ChromiumDriver` and `ChromiumOptions` are new. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Gecko driver](gecko.md)
- [Chromium driver documentation](https://appium.github.io/appium-chromium-driver)
