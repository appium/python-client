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

import httpretty

from appium.webdriver.webdriver import WebDriver
from drivers.xcuitest.tests.helper import ios_w3c_driver
from test.unit.helper.test_helper import appium_command, get_httpretty_request_body


class TestWebDriverKeyboardIOS:
    @httpretty.activate
    def test_hide_keyboard(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        assert isinstance(driver.hide_keyboard(), WebDriver)
        assert get_httpretty_request_body(httpretty.last_request()) == {'args': [{}], 'script': 'mobile: hideKeyboard'}

    @httpretty.activate
    def test_hide_keyboard_with_key(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        assert isinstance(driver.hide_keyboard(key_name='Done'), WebDriver)
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'args': [{'keys': ['Done']}],
            'script': 'mobile: hideKeyboard',
        }

    @httpretty.activate
    def test_hide_keyboard_with_key_and_strategy(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        assert isinstance(driver.hide_keyboard(strategy='pressKey', key='Done'), WebDriver)
        # only 'keys' works
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'args': [{'keys': ['Done']}],
            'script': 'mobile: hideKeyboard',
        }

    @httpretty.activate
    def test_is_keyboard_shown(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        driver.is_keyboard_shown(), WebDriver
        assert get_httpretty_request_body(httpretty.last_request()) == {'script': 'mobile: isKeyboardShown', 'args': []}

    @httpretty.activate
    def test_press_button(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        driver.press_button('Home')
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'script': 'mobile: pressButton',
            'args': [{'name': 'Home'}],
        }
