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

import httpretty

from appium.drivers.uiautomator2 import UiAutomator2Options
from appium.webdriver.webdriver import WebDriver
from test.helpers.constants import SERVER_URL_BASE
from test.unit.helper.test_helper import appium_command


def register_removed_session_endpoint():
    httpretty.register_uri(
        httpretty.GET,
        appium_command('/session/1234567890'),
        status=404,
        body=json.dumps({'value': {'error': 'unknown command', 'message': 'Unknown endpoint'}}),
    )


class SubWebDriver(WebDriver):
    def __init__(self, command_executor, options=None):
        super().__init__(
            command_executor=command_executor,
            options=options,
        )


class SubSubWebDriver(SubWebDriver):
    def __init__(self, command_executor, options=None):
        super().__init__(
            command_executor=command_executor,
            options=options,
        )


class TestSubModuleWebDriver:
    def android_w3c_driver(self, driver_class):
        response_body_json = json.dumps(
            {
                'sessionId': '1234567890',
                'capabilities': {
                    'platform': 'LINUX',
                    'desired': {
                        'platformName': 'Android',
                        'automationName': 'uiautomator2',
                        'platformVersion': '7.1.1',
                        'deviceName': 'Android Emulator',
                        'app': '/test/apps/ApiDemos-debug.apk',
                    },
                    'platformName': 'Android',
                    'automationName': 'uiautomator2',
                    'platformVersion': '7.1.1',
                    'deviceName': 'emulator-5554',
                    'app': '/test/apps/ApiDemos-debug.apk',
                    'deviceUDID': 'emulator-5554',
                    'appPackage': 'io.appium.android.apis',
                    'appWaitPackage': 'io.appium.android.apis',
                    'appActivity': 'io.appium.android.apis.ApiDemos',
                    'appWaitActivity': 'io.appium.android.apis.ApiDemos',
                },
            }
        )

        httpretty.register_uri(httpretty.POST, appium_command('/session'), body=response_body_json)

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }

        driver = driver_class(SERVER_URL_BASE, options=UiAutomator2Options().load_capabilities(desired_caps))
        return driver

    @httpretty.activate
    def test_clipboard_with_subclass(self):
        driver = self.android_w3c_driver(SubWebDriver)
        httpretty.register_uri(httpretty.GET, appium_command('/session/1234567890/context'), body='{"value": "NATIVE"}')
        assert driver.current_context == 'NATIVE'

    @httpretty.activate
    def test_clipboard_with_subsubclass(self):
        driver = self.android_w3c_driver(SubSubWebDriver)
        httpretty.register_uri(httpretty.GET, appium_command('/session/1234567890/context'), body='{"value": "NATIVE"}')
        assert driver.current_context == 'NATIVE'

    @httpretty.activate
    def test_compare_commands(self):
        driver_base = self.android_w3c_driver(WebDriver)
        driver_sub = self.android_w3c_driver(SubWebDriver)
        driver_subsub = self.android_w3c_driver(SubSubWebDriver)

        assert len(driver_base.command_executor._commands) == len(driver_sub.command_executor._commands)
        assert len(driver_base.command_executor._commands) == len(driver_subsub.command_executor._commands)
