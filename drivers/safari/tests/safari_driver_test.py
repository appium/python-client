import importlib
import json

import httpretty
import pytest

from appium.drivers.safari import SafariDriver, SafariOptions
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body


def _driver(options: SafariOptions) -> SafariDriver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'browserName': 'Safari'}}),
    )
    return SafariDriver(SERVER_URL_BASE, options=options)


class TestSafariDriver:
    @httpretty.activate
    def test_default_session_capabilities(self):
        driver = _driver(SafariOptions())

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'platformName': 'iOS', 'appium:automationName': 'Safari'}

    @httpretty.activate
    def test_desktop_session_capabilities(self):
        options = SafariOptions()
        options.platform_name = 'mac'
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['platformName'] == 'mac'

    @httpretty.activate
    def test_safari_prefixed_capabilities(self):
        options = SafariOptions()
        options.use_simulator = True
        options.device_type = 'iPhone'
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['safari:useSimulator'] is True
        assert caps['safari:deviceType'] == 'iPhone'

    @httpretty.activate
    def test_screen_recording_wire(self):
        driver = _driver(SafariOptions())
        httpretty.register_uri(
            httpretty.POST, appium_command('/session/1234567890/appium/start_recording_screen'), body='{"value": null}'
        )
        driver.start_recording_screen(timeLimit=5)

        assert get_httpretty_request_body(httpretty.last_request()) == {'options': {'timeLimit': 5}}

    def test_old_options_location_is_gone(self):
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module('appium.options.ios.safari')

    @httpretty.activate
    def test_stop_screen_recording_wire(self):
        driver = _driver(SafariOptions())
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/stop_recording_screen'),
            body='{"value": "dmlkZW8="}',
        )

        assert driver.stop_recording_screen(remotePath='http://up') == 'dmlkZW8='
        assert get_httpretty_request_body(httpretty.last_request()) == {'options': {'remotePath': 'http://up'}}
