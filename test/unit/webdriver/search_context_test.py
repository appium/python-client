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

from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webelement import WebElement as AppiumWebElement
from appium_testkit.mock_server import appium_command, generic_w3c_driver, get_httpretty_request_body


class TestWebDriverSearchContext:
    @pytest.mark.parametrize(
        ('by', 'strategy', 'selector'),
        [
            (AppiumBy.ID, 'id', 'id data'),
        ],
    )
    @httpretty.activate
    def test_find_element(self, by, strategy, selector):
        driver = generic_w3c_driver()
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

    @httpretty.activate
    def test_find_elements_by_id(self):
        driver = generic_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/elements'),
            body='{"value": [{"element-6066-11e4-a52e-4f735466cecf": "element-id1"}, '
            '{"element-6066-11e4-a52e-4f735466cecf": "element-id2"}]}',
        )
        els = driver.find_elements(
            by=AppiumBy.ID,
            value='id data',
        )

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['using'] == 'id'
        assert d['value'] == 'id data'
        assert isinstance(els[0], AppiumWebElement)

    @httpretty.activate
    def test_find_child_element_by_id(self):
        driver = generic_w3c_driver()
        element = AppiumWebElement(driver, 'element_id')
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/element/element_id/element'),
            body='{"value": {"element-6066-11e4-a52e-4f735466cecf": "child-element-id"}}',
        )
        el = element.find_element(
            by=AppiumBy.ID,
            value='id data',
        )

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['using'] == 'id'
        assert d['value'] == 'id data'
        assert isinstance(el, AppiumWebElement)
