import importlib
import json

import httpretty
import pytest

from appium.drivers.gecko import GeckoDriver, GeckoOptions
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body


def _driver(options: GeckoOptions) -> GeckoDriver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'browserName': 'firefox'}}),
    )
    return GeckoDriver(SERVER_URL_BASE, options=options)


class TestGeckoDriver:
    @httpretty.activate
    def test_default_session_capabilities(self):
        driver = _driver(GeckoOptions())

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'appium:automationName': 'Gecko'}

    @httpretty.activate
    def test_driver_specific_capabilities(self):
        options = GeckoOptions()
        options.system_port = 4444
        options.marionette_port = 2828
        options.firefox_options = {'args': ['-headless']}
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['appium:systemPort'] == 4444
        assert caps['appium:marionettePort'] == 2828
        assert caps['moz:firefoxOptions'] == {'args': ['-headless']}

    def test_old_options_location_is_gone(self):
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module('appium.options.gecko')
