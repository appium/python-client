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
from selenium.common import exceptions
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.errorhandler import ErrorCode

from appium import webdriver
from appium.common.exceptions import InvalidSwitchToTargetException, NoSuchContextException
from appium.options.android import UiAutomator2Options
from appium.webdriver.errorhandler import MobileErrorHandler
from test.helpers.constants import SERVER_URL_BASE
from test.unit.helper.test_helper import android_w3c_driver, appium_command


@pytest.mark.parametrize(
    ('error', 'message', 'expected'),
    [
        ('no such element', 'Missing element', exceptions.NoSuchElementException),
        ('detached shadow root', 'Detached', exceptions.DetachedShadowRootException),
        ('unknown command', 'Unknown command', exceptions.UnknownMethodException),
        ('unknown method', 'Unknown method', exceptions.UnknownMethodException),
        ('unsupported operation', 'Unsupported', exceptions.UnknownMethodException),
        ('unknown error', 'No such context found.', NoSuchContextException),
        ('unknown error', 'That command could not be executed in the current context.', InvalidSwitchToTargetException),
        ('invalid argument', 'No such context found.', exceptions.InvalidArgumentException),
        ('unknown error', 'Other error', exceptions.WebDriverException),
    ],
)
def test_w3c_exception_mapping(error, message, expected):
    response = {
        'status': 500,
        'value': json.dumps(
            {
                'value': {
                    'error': error,
                    'message': message,
                    'stacktrace': 'line1\nline2',
                }
            }
        ),
    }
    with pytest.raises(expected) as caught:
        MobileErrorHandler().check_response(response)
    assert type(caught.value) is expected
    assert caught.value.msg.startswith(message)
    assert caught.value.stacktrace == ['line1', 'line2']


@pytest.mark.parametrize('data', [{'text': 'Allow location?'}, {}])
@httpretty.activate
def test_driver_unexpected_alert_text(data):
    driver = android_w3c_driver()
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session/1234567890/element'),
        status=500,
        body=json.dumps(
            {
                'value': {
                    'error': 'unexpected alert open',
                    'message': 'Blocked',
                    'stacktrace': '',
                    'data': data,
                }
            }
        ),
    )
    with pytest.raises(exceptions.UnexpectedAlertPresentException) as caught:
        driver.find_element(By.ID, 'button')
    assert caught.value.alert_text == data.get('text')


@pytest.mark.parametrize(
    'response',
    [
        {'value': None},
        {'value': {'error': 'timeout', 'message': 'User script result'}},
        {'value': {'value': {'error': 'timeout', 'message': 'App API timed out'}}},
        {'value': '{"value": {"error": "no such element", "message": "Record not found"}}'},
        {'status': 0, 'value': '{"value": {"error": "timeout", "message": "ok"}}'},
        {'status': 7, 'value': {'message': 'Legacy error'}},
        {'status': 500, 'value': '{"status": 7, "value": {"message": "Legacy error"}}'},
    ],
)
def test_non_w3c_errors_are_not_interpreted(response):
    MobileErrorHandler().check_response(response)


@pytest.mark.parametrize(
    ('response', 'expected_msg'),
    [
        ({'status': 401, 'value': 'Authorization Required'}, 'Authorization Required'),
        ({'status': 502, 'value': '<html>502 Bad Gateway</html>'}, '<html>502 Bad Gateway</html>'),
        ({'status': 405, 'value': 'Method Not Allowed'}, 'Method Not Allowed'),
        ({'status': 500, 'value': ''}, 'HTTP error status: 500'),
        ({'status': 500, 'value': '["unexpected"]'}, '["unexpected"]'),
        ({'status': 500, 'value': '{"value": "Plain error string"}'}, 'Plain error string'),
        ({'status': 500, 'value': '{}'}, '{}'),
    ],
)
def test_non_w3c_http_error_responses_raise(response, expected_msg):
    with pytest.raises(exceptions.WebDriverException) as caught:
        MobileErrorHandler().check_response(response)
    assert type(caught.value) is exceptions.WebDriverException
    assert caught.value.msg is not None
    assert caught.value.msg.startswith(expected_msg)


@httpretty.activate
def test_driver_raises_on_http_proxy_and_auth_errors():
    driver = android_w3c_driver()

    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session/1234567890/element'),
        status=401,
        body='Unauthorized',
    )
    with pytest.raises(exceptions.WebDriverException) as auth_exc:
        driver.find_element(By.ID, 'btn')
    assert auth_exc.value.msg == 'Authorization Required'

    httpretty.register_uri(
        httpretty.GET,
        appium_command('/session/1234567890/appium/settings'),
        status=502,
        body='<html>502 Bad Gateway</html>',
    )
    with pytest.raises(exceptions.WebDriverException) as gateway_exc:
        driver.get_settings()
    assert gateway_exc.value.msg == '<html>502 Bad Gateway</html>'


@pytest.mark.parametrize(
    'payload',
    [
        {'value': {'error': 'timeout', 'message': 'App API timed out'}},
        '{"value": {"error": "no such element", "message": "Record not found"}}',
    ],
)
@httpretty.activate
def test_driver_returns_http_200_error_like_payloads(payload):
    driver = android_w3c_driver()
    url = appium_command('/session/1234567890/execute/sync')
    httpretty.register_uri(httpretty.POST, url, status=200, body=json.dumps({'value': payload}))
    assert driver.execute_script('return payload') == payload


@pytest.mark.parametrize(
    ('status', 'body', 'expected', 'expected_msg'),
    [
        (404, '{"value":{"error":"unknown command","message":"Bad path"}}', exceptions.UnknownMethodException, 'Bad path'),
        (403, '{"error":"Invalid credentials"}', exceptions.WebDriverException, '{"error": "Invalid credentials"}'),
        (500, '{"value":"Plain error string"}', exceptions.WebDriverException, 'Plain error string'),
        (503, '{"status":503,"message":"Unavailable"}', exceptions.WebDriverException, 'Unavailable'),
    ],
)
@httpretty.activate
def test_new_session_uses_mobile_error_handler(status, body, expected, expected_msg):
    httpretty.register_uri(httpretty.POST, f'{SERVER_URL_BASE}/session', status=status, body=body)
    with pytest.raises(expected) as caught:
        webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options())
    assert type(caught.value) is expected
    assert caught.value.msg is not None and caught.value.msg.startswith(expected_msg)


@httpretty.activate
def test_subclass_overriding_start_session_keeps_mobile_error_handler():
    class ExistingSessionDriver(webdriver.Remote):
        def start_session(self, capabilities, browser_profile=None):
            self.session_id = '1234567890'
            self.caps = {}

    driver = ExistingSessionDriver(SERVER_URL_BASE, options=UiAutomator2Options())
    httpretty.register_uri(
        httpretty.GET,
        appium_command('/session/1234567890/appium/settings'),
        status=403,
        body='{"error":"Invalid credentials"}',
    )
    with pytest.raises(exceptions.WebDriverException) as caught:
        driver.get_settings()
    assert type(caught.value) is exceptions.WebDriverException
    assert caught.value.msg == '{"error": "Invalid credentials"}'


@httpretty.activate
def test_subclass_custom_error_handler_in_start_client_runs_for_new_session():
    class CustomErrorHandler(MobileErrorHandler):
        def check_response(self, response):
            if response.get('status') == 403:
                raise PermissionError('Denied')

    class CustomHandlerDriver(webdriver.Remote):
        def start_client(self):
            self.error_handler = CustomErrorHandler()

    httpretty.register_uri(
        httpretty.POST,
        f'{SERVER_URL_BASE}/session',
        status=403,
        body='{"error":"Invalid credentials"}',
    )
    with pytest.raises(PermissionError, match='Denied'):
        CustomHandlerDriver(SERVER_URL_BASE, options=UiAutomator2Options())


@pytest.mark.parametrize(
    ('response', 'expected_msg'),
    [
        (
            {'status': ErrorCode.UNKNOWN_ERROR, 'value': '<html>307 Temporary Redirect</html>'},
            '<html>307 Temporary Redirect</html>',
        ),
        ({'status': ErrorCode.UNKNOWN_ERROR, 'value': ''}, 'Unknown error'),
        ({'status': ErrorCode.UNKNOWN_ERROR, 'value': None}, 'Unknown error'),
    ],
)
def test_unknown_error_sentinel_raises_webdriver_exception(response, expected_msg):
    with pytest.raises(exceptions.WebDriverException) as caught:
        MobileErrorHandler().check_response(response)
    assert type(caught.value) is exceptions.WebDriverException
    assert caught.value.msg == expected_msg


@pytest.mark.parametrize(
    ('status', 'body', 'expected_msg'),
    [
        (307, '<html>307 Temporary Redirect</html>', '<html>307 Temporary Redirect</html>'),
        (308, '<html>308 Permanent Redirect</html>', '<html>308 Permanent Redirect</html>'),
        (304, '', 'Unknown error'),
    ],
)
@httpretty.activate
def test_driver_raises_on_non_json_non_2xx_http_responses(status, body, expected_msg):
    driver = android_w3c_driver()
    httpretty.register_uri(
        httpretty.GET,
        appium_command('/session/1234567890/appium/settings'),
        status=status,
        body=body,
    )
    with pytest.raises(exceptions.WebDriverException) as caught:
        driver.get_settings()
    assert type(caught.value) is exceptions.WebDriverException
    assert caught.value.msg == expected_msg


@httpretty.activate
def test_new_session_raises_on_non_json_redirect_response():
    httpretty.register_uri(
        httpretty.POST,
        f'{SERVER_URL_BASE}/session',
        status=307,
        body='<html>307 Temporary Redirect</html>',
    )
    with pytest.raises(exceptions.WebDriverException) as caught:
        webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options())
    assert type(caught.value) is exceptions.WebDriverException
    assert caught.value.msg == '<html>307 Temporary Redirect</html>'


@httpretty.activate
def test_driver_allows_http_200_non_json_response():
    driver = android_w3c_driver()
    httpretty.register_uri(
        httpretty.GET,
        appium_command('/session/1234567890/appium/settings'),
        status=200,
        body='plain ok',
    )
    assert driver.get_settings() == 'plain ok'
