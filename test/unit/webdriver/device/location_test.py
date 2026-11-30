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
from selenium.common.exceptions import UnknownMethodException

from appium.webdriver.webdriver import WebDriver
from test.unit.helper.test_helper import android_w3c_driver, appium_command, get_httpretty_request_body, ios_w3c_driver

FLT_EPSILON = 1e-9


class TestWebDriverLocation:
    @httpretty.activate
    def test_toggle_location_services(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))
        assert isinstance(driver.toggle_location_services(), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['script'] == 'mobile: toggleGps'

    @httpretty.activate
    def test_set_location_float(self):
        driver = android_w3c_driver()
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
        driver = android_w3c_driver()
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
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/location'))
        assert isinstance(driver.set_location(11.1, 22.2, speed=23.2), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert abs(d['location']['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(d['location']['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(d['location']['speed'] - 23.2) <= FLT_EPSILON
        assert d['location'].get('altitude') is None

    @httpretty.activate
    def test_set_location_without_speed(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/location'))
        assert isinstance(driver.set_location(11.1, 22.2, 33.3), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert abs(d['location']['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(d['location']['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(d['location']['altitude'] - 33.3) <= FLT_EPSILON
        assert d['location'].get('speed') is None

    @httpretty.activate
    def test_location(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/location'),
            body='{"value": {"latitude": 11.1, "longitude": 22.2, "altitude": 33.3}}',
        )
        val = driver.location
        assert abs(val['latitude'] - 11.1) <= FLT_EPSILON
        assert abs(val['longitude'] - 22.2) <= FLT_EPSILON
        assert abs(val['altitude'] - 33.3) <= FLT_EPSILON

    @httpretty.activate
    def test_location_when_driver_only_supports_execute_method(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/location'),
            status=404,
            body='{"value": {"error": "unknown command", "message": "Unknown endpoint"}}',
        )
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
            body='{"value": {"latitude": 11.1, "longitude": 22.2, "altitude": 0}}',
        )
        assert driver.location == {'latitude': 11.1, 'longitude': 22.2, 'altitude': 0}
        assert get_httpretty_request_body(httpretty.last_request()) == {'script': 'mobile: getGeolocation', 'args': []}

    @httpretty.activate
    def test_ios_location_preserves_endpoint_error(self):
        driver = ios_w3c_driver()
        driver.caps['platformName'] = 'iOS'
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/location'),
            status=404,
            body='{"value": {"error": "unknown command", "message": "Unknown location endpoint"}}',
        )
        with pytest.raises(UnknownMethodException, match='Unknown location endpoint'):
            _ = driver.location
