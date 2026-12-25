#!/usr/bin/env python

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
from datetime import timedelta
from pathlib import Path

import httpretty

from appium.drivers.linux import LinuxBy, LinuxDriver, LinuxOptions
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body


class TestLinuxDriver:
    @httpretty.activate
    def test_session_capabilities(self):
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            body=json.dumps({'sessionId': '1234567890', 'capabilities': {'platformName': 'linux'}}),
        )
        options = LinuxOptions()
        options.app_path = 'gnome-calculator'

        driver = LinuxDriver(SERVER_URL_BASE, options=options)

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'platformName': 'linux', 'appium:automationName': 'Linux', 'appium:appPath': 'gnome-calculator'}

    def test_capabilities_wire_names_and_values(self):
        options = LinuxOptions()
        options.app_path = Path('usr') / 'bin' / 'app'
        options.arguments = ['--force-renderer-accessibility']
        options.environment = {'LANG': 'C'}
        options.process_id = 42
        options.no_reset = True
        options.launch_timeout = timedelta(seconds=30)
        options.click_settle_delay = 100
        options.search_all_windows = True
        options.skip_app_kill = True
        options.webview_enabled = True
        options.webview_devtools_port = 10900
        options.chromedriver_executable = Path('tools') / 'chromedriver'
        options.chromedriver_executable_dir = Path('tools')
        options.chromedriver_forward_bidi = True

        assert options.launch_timeout == timedelta(seconds=30)
        assert options.click_settle_delay == timedelta(milliseconds=100)
        assert options.to_w3c()['capabilities']['alwaysMatch'] == {
            'platformName': 'linux',
            'appium:automationName': 'Linux',
            'appium:appPath': str(Path('usr') / 'bin' / 'app'),
            'appium:arguments': ['--force-renderer-accessibility'],
            'appium:environment': {'LANG': 'C'},
            'appium:processId': 42,
            'appium:noReset': True,
            'appium:launchTimeout': 30000,
            'appium:clickSettleDelay': 100,
            'appium:searchAllWindows': True,
            'appium:skipAppKill': True,
            'appium:webviewEnabled': True,
            'appium:webviewDevtoolsPort': 10900,
            'appium:chromedriverExecutable': str(Path('tools') / 'chromedriver'),
            'appium:chromedriverExecutableDir': 'tools',
            'appium:chromedriverForwardBiDi': True,
        }

    def test_unset_timeouts_are_none(self):
        options = LinuxOptions()

        assert options.launch_timeout is None
        assert options.click_settle_delay is None

    def test_locators_extend_core(self):
        assert issubclass(LinuxBy, AppiumBy)
        assert LinuxBy.LINUX_PREDICATE == '-linux predicate string'
        assert LinuxBy.LINUX_CLASS_CHAIN == '-linux class chain'
        assert LinuxBy.ACCESSIBILITY_ID == 'accessibility id'
