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
import pytest

from drivers.xcuitest.tests.helper import ios_w3c_driver
from test.unit.helper.test_helper import appium_command, get_httpretty_request_body


class TestWebDriverExecuteMobileCommand:
    @httpretty.activate
    def test_press_button(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
            body='{"value": null}',
        )

        returned = driver.press_button('home')

        assert returned is driver
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'script': 'mobile: pressButton',
            'args': [{'name': 'home'}],
        }

    @pytest.mark.parametrize('driver_func', [ios_w3c_driver])
    @httpretty.activate
    def test_battery_info(self, driver_func):
        driver = driver_func()
        expected = {'level': 0.85, 'state': 2}
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
            body=json.dumps({'value': expected}),
        )

        result = driver.battery_info

        assert result == expected
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'script': 'mobile: batteryInfo',
            'args': [],
        }
