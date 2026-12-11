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
from appium_testkit.mock_server import appium_command, get_httpretty_request_body
from appium_testkit.wire import assert_last_wire
from drivers.espresso.tests.helper import espresso_w3c_driver

FLT_EPSILON = 1e-9


class TestWebDriverLocation:
    @httpretty.activate
    def test_toggle_location_services(self):
        driver = espresso_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        assert isinstance(driver.toggle_location_services(), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['script'] == 'mobile: toggleGps'

    @httpretty.activate
    def test_set_location_float(self):
        driver = espresso_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/location'))
        assert isinstance(driver.set_location(11.1, 22.2, 33.3, 23.2, 12), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert abs(d['location']['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(d['location']['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(d['location']['altitude'] - 33.3) <= FLT_EPSILON
        assert abs(d['location']['speed'] - 23.2) <= FLT_EPSILON
        assert abs(d['location']['satellites'] - 12) <= FLT_EPSILON

    @httpretty.activate
    def test_set_location_str(self):
        driver = espresso_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/location'))
        assert isinstance(driver.set_location('11.1', '22.2', '33.3', '23.2', '12'), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['location']['latitude'] == '11.1'
        assert d['location']['longitude'] == '22.2'
        assert d['location']['altitude'] == '33.3'
        assert d['location']['speed'] == '23.2'
        assert d['location']['satellites'] == '12'

    @httpretty.activate
    def test_set_location_without_altitude(self):
        driver = espresso_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/location'))
        assert isinstance(driver.set_location(11.1, 22.2, speed=23.2), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert abs(d['location']['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(d['location']['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(d['location']['speed'] - 23.2) <= FLT_EPSILON
        assert d['location'].get('altitude') is None

    @httpretty.activate
    def test_set_location_without_speed(self):
        driver = espresso_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/location'))
        assert isinstance(driver.set_location(11.1, 22.2, 33.3), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert abs(d['location']['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(d['location']['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(d['location']['altitude'] - 33.3) <= FLT_EPSILON
        assert d['location'].get('speed') is None

    @httpretty.activate
    def test_location(self):
        driver = espresso_w3c_driver()
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/location'),
            body='{"value": {"latitude": 11.1, "longitude": 22.2, "altitude": 33.3}}',
        )
        val = driver.location
        assert_last_wire('GET', '/session/$sessionId/location')
        assert abs(val['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(val['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(val['altitude'] - 33.3) <= FLT_EPSILON
