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

from appium.drivers.uiautomator2.extensions.network import NetSpeed
from appium.webdriver.webdriver import WebDriver
from drivers.uiautomator2.tests.helper import android_w3c_driver
from test.unit.helper.test_helper import appium_command, get_httpretty_request_body


class TestWebDriverNetwork:
    @httpretty.activate
    def test_network_connection(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
            body='{"value": {"wifi": true, "data": false, "airplaneMode": false}}',
        )
        assert driver.network_connection == 2

    @httpretty.activate
    def test_set_network_connection(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
            body='{"value": {"wifi": true, "data": false, "airplaneMode": false}}',
        )
        assert driver.set_network_connection(2) == 2

        d = get_httpretty_request_body(httpretty.latest_requests()[-4])
        assert d['script'] == 'mobile: setConnectivity'
        assert d['args'][0]['wifi'] is True

    @httpretty.activate
    def test_set_network_speed(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )
        assert isinstance(driver.set_network_speed(NetSpeed.LTE), WebDriver)

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['args'][0]['speed'] == NetSpeed.LTE

    @httpretty.activate
    def test_toggle_wifi(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
            body='{"value": {"wifi": true, "data": false, "airplaneMode": false}}',
        )
        assert isinstance(driver.toggle_wifi(), WebDriver)
