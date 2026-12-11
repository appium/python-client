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
import logging

import httpretty

from test.unit.helper.test_helper import android_w3c_driver, appium_command


class TestWebDriverSession:
    @httpretty.activate
    def test_events_returns_session_events(self):
        driver = android_w3c_driver()
        expected_events = {
            'commands': [{'cmd': 'createSession', 'startTime': 1700000000000, 'endTime': 1700000000500}],
            'newSessionRequested': [1700000000000],
        }
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890'),
            body=json.dumps({'value': {'events': expected_events}}),
        )

        assert driver.events == expected_events
        assert httpretty.last_request().method == 'GET'

    @httpretty.activate
    def test_events_returns_empty_dict_when_key_missing(self, caplog):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890'),
            body=json.dumps({'value': {'platformName': 'Android'}}),
        )

        with caplog.at_level(logging.WARNING, logger='appium._internal.logger'):
            result = driver.events

        assert result == {}
        assert any('Could not find events information' in rec.message for rec in caplog.records)

    @httpretty.activate
    def test_events_returns_empty_dict_on_server_error(self, caplog):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890'),
            status=500,
            body=json.dumps({'value': {'error': 'unknown error', 'message': 'session lookup failed'}}),
        )

        with caplog.at_level(logging.WARNING, logger='appium._internal.logger'):
            result = driver.events

        assert result == {}
        assert any('Could not find events information' in rec.message for rec in caplog.records)
