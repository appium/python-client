# Troubleshooting

## After Upgrading to v7

| Symptom | Cause and fix |
|---|---|
| `ModuleNotFoundError: No module named 'appium.drivers.uiautomator2'` (or another driver or plugin) | The driver is its own distribution now. Install it: `pip install "Appium-Python-Client[uiautomator2]"`. See [installation](installation.md) |
| `ModuleNotFoundError: No module named 'appium.options.android'` (or `.ios`, `.mac`, ...) | The old import path. Run the [codemod](../migration/v6-to-v7.md#step-2-run-the-codemod) or import from `appium.drivers.<name>` |
| `AttributeError: 'WebDriver' object has no attribute 'press_keycode'` (or `install_app`, `lock`, ...) | `webdriver.Remote` is the generic driver. Use the class of your driver, `UiAutomator2Driver` for example. See [device commands](../migration/v6-to-v7.md#device-commands-are-on-the-driver-class) |
| `AttributeError: ... has no attribute 'get_images_similarity'` (or `execute_driver`) | These are plugin commands now: `ImagesPlugin(driver)`, `ExecuteDriverPlugin(driver)`. See the [plugins](../plugins/index.md) |
| `ValueError` when a driver is created with an extension | The extension method has the name of a driver method. Set a `clash_policy` on it. See [the extension API](../migration/v6-to-v7.md#extension-api) |

## The Session Does Not Start

`WebDriverException` carries the message of the server, which says what is wrong. The usual reasons:

- **The server is not reachable.** The address and the base path of the client have to match the server: Appium 2 and later listen on
  `/`, Appium 1 on `/wd/hub`. Open `http://127.0.0.1:4723/status` in a browser.
- **The driver is not installed on the server.** `appium driver list --installed` lists the installed drivers, and
  `appium driver doctor <name>` checks that a driver has what it needs (Xcode, the Android SDK, ...).
- **The capabilities do not match.** `platformName` and `appium:automationName` select the driver. The options classes set them for you;
  with `AppiumOptions` set them yourself. Capabilities of a driver need the `appium:` prefix (the options classes add it).
- **The server needs a feature that is not enabled.** Some commands and capabilities need an insecure feature, such as
  `--relaxed-security` or `--allow-insecure=*:execute_driver_script`. The error names it. Plugins have to be enabled with
  `--use-plugins`.

The log of the Appium server has the details: start it in a terminal, or capture the output of [`AppiumService`](../concepts/local-server.md).

## A Command Is Slow or Times Out

- The client waits 120 seconds for the answer to a request. Raise `timeout` in the client configuration for a command that takes
  longer: see [connection](../concepts/connection.md#http-request-read-timeout).
- A slow element lookup is usually an XPath over a big page. Use an accessibility id or the native strategies of the driver:
  [finding elements](../guides/locators.md).
- The first session of Espresso, Mac2 and the real devices of XCUITest builds something on the machine and takes minutes. Each driver page
  names the timeout to raise.

## An Element Is Not Found

- It may not be there yet: [wait for it](../guides/locators.md#wait-for-an-element).
- It may be in a web view: check `driver.contexts` and [switch the context](../concepts/settings-and-contexts.md).
- Look at what the driver sees. `driver.page_source` is the tree the locators work on, and the option `print_page_source_on_find_failure`
  prints it when a lookup fails.

## See the Requests

The client sends one HTTP request per command. Log them with the standard library:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

Selenium logs every request and response, and urllib3 the connections.

## Still Stuck

Search the [issues of the client](https://github.com/appium/python-client/issues) and those of the server driver you use. When you
open one, add the versions (client, Selenium, Appium, the driver), the capabilities and the log of the server.
