# Appium Python Client

[![PyPI version](https://badge.fury.io/py/Appium-Python-Client.svg)](https://badge.fury.io/py/Appium-Python-Client)
[![Downloads](https://pepy.tech/badge/appium-python-client)](https://pepy.tech/project/appium-python-client)

[![Functional Tests](https://github.com/appium/python-client/actions/workflows/functional-test.yml/badge.svg)](https://github.com/appium/python-client/actions/workflows/functional-test.yml)

An extension library for adding [WebDriver Protocol](https://www.w3.org/TR/webdriver/) and Appium commands to the Selenium Python language binding for use with the mobile testing framework [Appium](https://appium.io).

## Getting the Appium Python client

The core `Appium-Python-Client` comes with the drivers and plugins you pick as extras (one distribution each):

```shell
pip install "Appium-Python-Client[uiautomator2]"
pip install "Appium-Python-Client[all]"
```

See [Installation](docs/getting-started/installation.md) for the list of extras and the other ways to install.
The Selenium and Python versions each client release supports are in [Compatibility](docs/compatibility.md).

## Documentation

The documentation of this beta is at https://appium.github.io/python-client/beta/ (the `latest` version is published with the first
stable v7 release). The sources are in [`docs/`](docs/index.md), built with Zensical (`make docs-serve` to preview):

- [First session](docs/getting-started/first-session.md)
- [Connection: direct connect, SSL, custom connection, timeouts](docs/concepts/connection.md)
- [Migration from v6 to v7](docs/migration/v6-to-v7.md) and [older versions](docs/migration/older.md)
- [Extending the client](docs/extending/driver-client.md)
- [Development](docs/contributing/development.md)

The API reference is part of the site, generated from the docstrings. The 6.x documentation stays at
https://appium.github.io/python-client-sphinx/.

## License

Apache License v2
