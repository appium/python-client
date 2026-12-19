# Appium Python Client

An extension library for adding [WebDriver Protocol](https://www.w3.org/TR/webdriver/) and Appium commands to the
[Selenium Python binding](https://pypi.org/project/selenium/) for use with the mobile testing framework [Appium](https://appium.io).

```python
from appium import webdriver
```

Since v7 the client is modular: the core `Appium-Python-Client` holds the WebDriver, options and extension machinery, and every automation
driver and plugin is its own distribution that you install next to it (for example `Appium-Python-Client[uiautomator2]`). The core alone also runs a session with any Appium driver
([core only](getting-started/first-session.md#core-only-any-appium-driver)).

- **[Installation](getting-started/installation.md)**: the core, the drivers and plugins, and their extras.
- **[First session](getting-started/first-session.md)**: start a session and find an element.
- **[Compatibility](compatibility.md)**: client, Selenium and Python versions.
- **[Drivers](drivers/index.md)** and **[plugins](plugins/index.md)**: one page for each, with its install line, options, locators and commands.
- **[API reference](api/index.md)**: generated from the docstrings.
- **[Guides](guides/locators.md)**: how-to guides for common tasks, and the migration from older versions.
- **[Extending](extending/driver-client.md) and [contributing](contributing/development.md)**: write a client for your own driver or plugin, development setup, testing, CI and releases.

The source is at [github.com/appium/python-client](https://github.com/appium/python-client).
