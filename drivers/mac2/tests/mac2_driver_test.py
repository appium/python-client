import json

import httpretty
import pytest

from appium.drivers.mac2 import Mac2By, Mac2Driver, Mac2Options
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body


def _driver() -> Mac2Driver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'platformName': 'mac'}}),
    )
    return Mac2Driver(SERVER_URL_BASE, options=Mac2Options().load_capabilities({'appium:bundleId': 'com.apple.TextEdit'}))


class TestMac2Driver:
    @httpretty.activate
    def test_session_capabilities(self):
        driver = _driver()

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'platformName': 'Mac', 'appium:automationName': 'Mac2', 'appium:bundleId': 'com.apple.TextEdit'}

    @httpretty.activate
    def test_screen_recording_wire(self):
        driver = _driver()
        httpretty.register_uri(
            httpretty.POST, appium_command('/session/1234567890/appium/start_recording_screen'), body='{"value": null}'
        )
        httpretty.register_uri(
            httpretty.POST, appium_command('/session/1234567890/appium/stop_recording_screen'), body='{"value": "dmlkZW8="}'
        )

        driver.start_recording_screen(videoFps=10)
        assert get_httpretty_request_body(httpretty.last_request()) == {'options': {'videoFps': 10}}
        assert driver.stop_recording_screen() == 'dmlkZW8='

    def test_locators_extend_core(self):
        assert issubclass(Mac2By, AppiumBy)
        assert Mac2By.IOS_PREDICATE == '-ios predicate string'
        assert Mac2By.IOS_CLASS_CHAIN == '-ios class chain'
        assert Mac2By.ACCESSIBILITY_ID == 'accessibility id'

    def test_old_options_module_is_gone(self):
        with pytest.raises(ModuleNotFoundError):
            __import__('appium.options.mac')
