# Execute Driver Plugin

Runs a script of many driver commands in one request, so that a long sequence does not pay the round trip of every command. It is the
client of the [Appium execute-driver plugin](https://github.com/appium/appium/tree/master/packages/execute-driver-plugin).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-execute-driver-plugin` (extra `execute-driver`) |
| Import package | `appium.plugins.execute_driver` |
| Plugin class | [`ExecuteDriverPlugin`][appium.plugins.execute_driver.plugin.ExecuteDriverPlugin] wraps a driver |
| Mixin | [`ExecuteDriverMixin`][appium.plugins.execute_driver.mixin.ExecuteDriverMixin] adds the method to your own driver class |
| Result class | [`ExecuteDriverResult`][appium.plugins.execute_driver.mixin.ExecuteDriverResult] (`result`, `logs`) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[execute-driver]"
```

On the server side: `appium plugin install execute-driver`, and start the server with the plugin and the insecure feature it needs:

```shell
appium --use-plugins=execute-driver --allow-insecure='*:execute_driver_script'
```

## Run a Script

Wrap any driver in `ExecuteDriverPlugin`. The script is JavaScript that runs on the server with a `driver` object (WebdriverIO) for the
current session; what it returns is the `result`, and what it logs through `console` is in `logs`. Elements in the result are
converted to `WebElement`.

```python
--8<-- "execute_driver.py:run"
```

`script_type` defaults to `webdriverio`, `timeout_ms` limits how long the server lets the script run. A script that throws raises
`WebDriverException` with the original message.

## Requirements and Known Limitations

- The server must allow the `execute_driver_script` feature, as above: the script runs on the server, so enable it only where the
  clients are trusted.
- To keep the v6 call style (`driver.execute_driver(...)`), mix `ExecuteDriverMixin` into your own driver class, as the
  [images plugin](images.md#keep-the-old-call-style) shows for its mixin.

!!! note "Coming from v6"
    `execute_driver` is no longer on `webdriver.Remote` and the driver classes: use `ExecuteDriverPlugin(driver)` or the mixin;
    `ExecuteDriver.Result` is `ExecuteDriverResult`. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Plugins](index.md)
- [Execute driver plugin documentation](https://github.com/appium/appium/tree/master/packages/execute-driver-plugin)
