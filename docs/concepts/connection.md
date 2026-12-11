# Connection

## Direct connect URLs

If your Selenium/Appium server decorates the new session capabilities response with the following keys (with or without the `appium:` prefix):

- `directConnectProtocol` (`appium:directConnectProtocol`)
- `directConnectHost` (`appium:directConnectHost`)
- `directConnectPort` (`appium:directConnectPort`)
- `directConnectPath` (`appium:directConnectPath`)

Then python client will switch its endpoint to the one specified by the values of those keys.

```python
--8 < --'connection.py:direct-connect'
```

Only the endpoint the client talks to is replaced. The rest of the given `client_config`,
such as `timeout`, `init_args_for_pool_manager`, proxy, certificates and authentication
settings, keeps being applied to the requests sent to the direct connect endpoint.

## Relax SSL validation

Set `ignore_certificates=True` in the client configuration to send commands to a host with an invalid certificate, such as a
self-signed one. (The `strict_ssl` argument of `webdriver.Remote` was removed in v5, see [older versions](../migration/older.md).)

```python
--8 < --'connection.py:ssl'
```

## Custom `AppiumConnection`

The first argument of `webdriver.Remote` can set an arbitrary command executor for you.

1. Set init arguments for the pool manager Appium Python Client uses to manage HTTP requests.

    ```python
    --8 < --'connection.py:pool-manager'
    ```

2. Define a subclass of [`AppiumConnection`][appium.webdriver.appium_connection.AppiumConnection]

    ```python
    --8 < --'connection.py:custom-connection'
    ```

    and pass an instance of it as the command executor

    ```python
    --8 < --'connection.py:custom-connection-use'
    ```

The `AppiumConnection` can set `selenium.webdriver.remote.client_config.ClientConfig` as well.

## HTTP request read timeout

Appium Python Client has `120` seconds read timeout on each HTTP request since the version v4.3.0 because of
the corresponding selenium binding version.
You have two methods to extend the read timeout.

1. **Recommend** Configure timeout via [`AppiumClientConfig`][appium.webdriver.client_config.AppiumClientConfig] or `selenium.webdriver.remote.client_config.ClientConfig`
    - `timeout` argument, or
    - `init_args_for_pool_manager` argument for `urllib3.PoolManager`
2. Set `GLOBAL_DEFAULT_TIMEOUT` environment variable
    - This env var will be removed from the selenium binding ([issue](https://github.com/SeleniumHQ/selenium/issues/15604))
