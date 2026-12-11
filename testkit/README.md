# Appium Python client testkit

Test helpers for this repository and for third-party driver clients. Never published (`Private :: Do Not Upload`); it lives in the uv workspace and is installed with the dev group.

```python
import httpretty

from appium_testkit.mock_server import appium_command, mock_session
from appium_testkit.wire import assert_last_wire


@httpretty.activate
def test_my_command():
    driver = mock_session(MyDriver, MyOptions(), capabilities={'platformName': 'My'})
    httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/my/path'), body='{"value": 1}')

    assert driver.my_command() == 1
    assert_last_wire('POST', '/session/$sessionId/my/path', {'a': 1})
```

- `appium_testkit.mock_server`: `mock_session(driver_class, options, capabilities)` starts a session against a mock server (httpretty), no server or device needed; `appium_command`, `register_session`, `generic_w3c_driver`.
- `appium_testkit.wire`: `last_wire()` and `assert_last_wire(method, path, body)` assert what the client sent.
- `appium_testkit.functional`: helpers of the functional (e2e) tests (`wait_for_element`, ports, CI detection); they need a running Appium server.
- `appium_testkit.constants`: `SERVER_URL_BASE` (`APPIUM_TEST_SERVER_HOST` / `APPIUM_TEST_SERVER_PORT`).
