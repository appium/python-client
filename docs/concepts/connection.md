# Connection

## Direct connect URLs

If your Selenium/Appium server decorates the new session capabilities response with the following keys (with or without the `appium:` prefix):

- `directConnectProtocol` (`appium:directConnectProtocol`)
- `directConnectHost` (`appium:directConnectHost`)
- `directConnectPort` (`appium:directConnectPort`)
- `directConnectPath` (`appium:directConnectPath`)

Then python client will switch its endpoint to the one specified by the values of those keys.

```python
from appium import webdriver

# Options are only available since client version 2.3.0
# If you use an older client then switch to desired_capabilities
# instead: https://github.com/appium/python-client/pull/720
from appium.drivers.xcuitest import XCUITestOptions
from appium.webdriver.client_config import AppiumClientConfig

# load_capabilities API could be used to
# load options mapping stored in a dictionary
options = XCUITestOptions().load_capabilities(
    {
        'platformVersion': '13.4',
        'deviceName': 'iPhone Simulator',
        'app': '/full/path/to/app/UICatalog.app.zip',
    }
)

client_config = AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723', direct_connection=True)

driver = webdriver.Remote(
    # Appium1 points to http://127.0.0.1:4723/wd/hub by default
    'http://127.0.0.1:4723',
    options=options,
    client_config=client_config,
)
```

Only the endpoint the client talks to is replaced. The rest of the given `client_config`,
such as `timeout`, `init_args_for_pool_manager`, proxy, certificates and authentication
settings, keeps being applied to the requests sent to the direct connect endpoint.

## Relax SSL validation

`strict_ssl` option allows you to send commands to an invalid certificate host like a self-signed one.

```python
from appium import webdriver

# Options are only available since client version 2.3.0
# If you use an older client then switch to desired_capabilities
# instead: https://github.com/appium/python-client/pull/720
from appium.options.common import AppiumOptions

options = AppiumOptions()
options.platform_name = 'mac'
options.automation_name = 'safari'
# set_capability API allows to provide any custom option
# calls to it could be chained
options.set_capability('browser_name', 'safari')

# Appium1 points to http://127.0.0.1:4723/wd/hub by default
driver = webdriver.Remote('http://127.0.0.1:4723', options=options, strict_ssl=False)
```

Since Appium Python client v4.3.0, we recommend using `selenium.webdriver.remote.client_config.ClientConfig`
instead of giving `strict_ssl` as an argument of `webdriver.Remote` below to configure the validation.

```python
from appium import webdriver

from selenium.webdriver.remote.client_config import ClientConfig

client_config = ClientConfig(remote_server_addr='http://127.0.0.1:4723', ignore_certificates=True)
driver = webdriver.Remote(client_config.remote_server_addr, options=options, client_config=client_config)
```

## Custom `AppiumConnection`

The first argument of `webdriver.Remote` can set an arbitrary command executor for you.

1. Set init arguments for the pool manager Appium Python client uses to manage HTTP requests.

```python
from appium import webdriver
from appium.drivers.xcuitest import XCUITestOptions

import urllib3
from appium.webdriver.appium_connection import AppiumConnection
from appium.webdriver.client_config import AppiumClientConfig

# Retry connection error up to 3 times.
# Selenium passes the arguments under the nested 'init_args_for_pool_manager' key to urllib3.PoolManager.
init_args_for_pool_manager = {
    'init_args_for_pool_manager': {'retries': urllib3.util.retry.Retry(total=3, connect=3, read=False)}
}
client_config = AppiumClientConfig(
    remote_server_addr='http://127.0.0.1:4723', init_args_for_pool_manager=init_args_for_pool_manager
)
appium_executor = AppiumConnection(client_config=client_config)

options = XCUITestOptions()
options.platform_version = '13.4'
options.udid = '123456789ABC'
options.app = '/full/path/to/app/UICatalog.app.zip'
driver = webdriver.Remote(appium_executor, options=options)
```


2. Define a subclass of `AppiumConnection`

```python
from appium import webdriver
from appium.drivers.xcuitest import XCUITestOptions

from appium.webdriver.appium_connection import AppiumConnection


class CustomAppiumConnection(AppiumConnection):
    # Can add your own methods for the custom class
    pass


custom_executor = CustomAppiumConnection(remote_server_addr='http://127.0.0.1:4723')

options = XCUITestOptions().load_capabilities(
    {
        'platformVersion': '13.4',
        'deviceName': 'iPhone Simulator',
        'app': '/full/path/to/app/UICatalog.app.zip',
    }
)
driver = webdriver.Remote(custom_executor, options=options)
```

The `AppiumConnection` can set `selenium.webdriver.remote.client_config.ClientConfig` as well.

## HTTP request read timeout

Appium Python Client has `120` seconds read timeout on each HTTP request since the version v4.3.0 because of
the corresponding selenium binding version.
You have two methods to extend the read timeout.

1. **Recommend** Configure timeout via `appium.webdriver.client_config.AppiumClientConfig` or `selenium.webdriver.remote.client_config.ClientConfig`
    - `timeout` argument, or
    - `init_args_for_pool_manager` argument for `urllib3.PoolManager`
2. Set `GLOBAL_DEFAULT_TIMEOUT` environment variable
    - This env var will be removed from the selenium binding ([issue](https://github.com/SeleniumHQ/selenium/issues/15604))
