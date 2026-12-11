import json

import httpretty

from appium.drivers.chromium import ChromiumDriver, ChromiumOptions
from appium.webdriver.webdriver import WebDriver
from test.helpers.constants import SERVER_URL_BASE
from test.unit.helper.test_helper import appium_command, get_httpretty_request_body


def _driver(options: ChromiumOptions) -> ChromiumDriver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'browserName': 'chrome'}}),
    )
    return ChromiumDriver(SERVER_URL_BASE, options=options)


class TestChromiumDriver:
    @httpretty.activate
    def test_default_session_capabilities(self):
        driver = _driver(ChromiumOptions())

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'appium:automationName': 'Chromium'}

    @httpretty.activate
    def test_driver_specific_capabilities(self):
        options = ChromiumOptions()
        options.browser_name = 'MicrosoftEdge'
        options.chromedriver_port = 9516
        options.executable_dir = '/opt/drivers'
        options.autodownload_enabled = False
        options.edge_options = {'args': ['--headless']}
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['browserName'] == 'MicrosoftEdge'
        assert caps['appium:chromedriverPort'] == 9516
        assert caps['appium:executableDir'] == '/opt/drivers'
        assert caps['appium:autodownloadEnabled'] is False
        # vendor-prefixed caps carry no appium: prefix
        assert caps['ms:edgeOptions'] == {'args': ['--headless']}
