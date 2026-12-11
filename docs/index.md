# Appium Python Client

An extension library for adding [WebDriver Protocol](https://www.w3.org/TR/webdriver/) and Appium commands to the
[Selenium Python binding](https://pypi.org/project/selenium/) for use with the mobile testing framework [Appium](https://appium.io).

```python
from appium import webdriver
```

Since v7 the client is modular: the core `Appium-Python-Client` holds the WebDriver, options and extension machinery, and every automation
driver and plugin is its own distribution that you install next to it (for example `Appium-Python-Client[uiautomator2]`).

- **[Installation](getting-started/installation.md)**: the core, the drivers and plugins, and their extras.
- **[First session](getting-started/first-session.md)**: start a session and find an element.
- **[Drivers](drivers/index.md)** and **[plugins](plugins/index.md)**: one page for each, with its install line, options, locators and commands.
- **[API reference](api/index.md)**: generated from the docstrings.
- **[Compatibility](compatibility.md)**: client, Selenium and Python versions.
- **[Connection](concepts/connection.md)**: direct connect, SSL, custom connections and timeouts.
- **[Migration](migration/v6-to-v7.md)**: from v6 to v7, and the older guides.
- **[Extending the client](extending/driver-client.md)**: write a client for your own driver or plugin.
- **[Contributing](contributing/development.md)**: development setup, testing, CI and releases.

The source is at [github.com/appium/python-client](https://github.com/appium/python-client).
