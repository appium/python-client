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
import pytest

from appium.drivers.uiautomator2 import UiAutomator2By
from appium.webdriver.webelement import WebElement as AppiumWebElement
from appium_testkit.mock_server import appium_command, get_httpretty_request_body
from drivers.uiautomator2.tests.helper import android_w3c_driver


class TestUiAutomator2SearchContext:
    @pytest.mark.parametrize('by', [UiAutomator2By, UiAutomator2By()])
    def test_android_uiautomator_deprecation(self, by):
        with pytest.warns(DeprecationWarning, match='Use ANDROID_PREDICATE or ANDROID_CLASS_CHAIN'):
            assert by.ANDROID_UIAUTOMATOR == '-android uiautomator'

    @pytest.mark.parametrize(
        ('by', 'strategy', 'selector'),
        [
            (UiAutomator2By.ANDROID_PREDICATE, '-android predicate string', "text == 'Gallery'"),
            (UiAutomator2By.ANDROID_CLASS_CHAIN, '-android class chain', '**/android.widget.Button[2]'),
        ],
    )
    @httpretty.activate
    def test_find_element(self, by, strategy, selector):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/element'),
            body='{"value": {"element-6066-11e4-a52e-4f735466cecf": "element-id"}}',
        )
        el = driver.find_element(by=by, value=selector)

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['using'] == strategy
        assert d['value'] == selector
        assert isinstance(el, AppiumWebElement)
