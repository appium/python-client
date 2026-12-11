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

from appium.drivers.uiautomator2.extensions.nativekey import AndroidKeyMetastate
from appium.webdriver.webdriver import WebDriver
from drivers.uiautomator2.tests.helper import android_w3c_driver
from test.unit.helper.test_helper import appium_command, get_httpretty_request_body


class TestWebDriverKeyboardAndroid:
    @httpretty.activate
    def test_hide_keyboard(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        assert isinstance(driver.hide_keyboard(), WebDriver)

    @httpretty.activate
    def test_press_keycode(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'), body='{"value": "86"}')
        driver.press_keycode(86)
        d = get_httpretty_request_body(httpretty.last_request())
        assert d['script'] == 'mobile: pressKey'
        assert d['args'][0]['keycode'] == 86

    @httpretty.activate
    def test_long_press_keycode(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'), body='{"value": "86"}')
        driver.long_press_keycode(86)
        d = get_httpretty_request_body(httpretty.last_request())
        assert d['script'] == 'mobile: pressKey'
        assert d['args'][0]['keycode'] == 86
        assert d['args'][0]['isLongPress'] is True

    @httpretty.activate
    def test_keyevent(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'), body='{"value": "86"}')
        assert isinstance(driver.keyevent(86), WebDriver)

    @httpretty.activate
    def test_press_keycode_with_flags(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        # metastate is META_SHIFT_ON and META_NUM_LOCK_ON
        # flags is CANCELFLAG_CANCELEDED, FLAG_KEEP_TOUCH_MODE, FLAG_FROM_SYSTEM
        assert isinstance(
            driver.press_keycode(
                86,
                metastate=AndroidKeyMetastate.META_SHIFT_ON | AndroidKeyMetastate.META_NUM_LOCK_ON,
                flags=0x20 | 0x00000004 | 0x00000008,
            ),
            WebDriver,
        )

    @httpretty.activate
    def test_long_press_keycode_with_flags(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        # metastate is META_SHIFT_ON and META_NUM_LOCK_ON
        # flags is CANCELFLAG_CANCELEDED, FLAG_KEEP_TOUCH_MODE, FLAG_FROM_SYSTEM
        assert isinstance(
            driver.long_press_keycode(
                86,
                metastate=AndroidKeyMetastate.META_SHIFT_ON | AndroidKeyMetastate.META_NUM_LOCK_ON,
                flags=0x20 | 0x00000004 | 0x00000008,
            ),
            WebDriver,
        )
