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

import importlib
import json
from datetime import timedelta

import httpretty
import pytest
from selenium.common.exceptions import WebDriverException

from appium.drivers.flutter_integration import FlutterBy, FlutterIntegrationDriver, FlutterOptions
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE


def test_flutter_locators():
    assert issubclass(FlutterBy, AppiumBy)
    assert FlutterBy.FLUTTER_INTEGRATION_SEMANTICS_LABEL == '-flutter semantics label'
    assert FlutterBy.FLUTTER_INTEGRATION_TYPE == '-flutter type'
    assert FlutterBy.FLUTTER_INTEGRATION_KEY == '-flutter key'
    assert FlutterBy.FLUTTER_INTEGRATION_TEXT == '-flutter text'
    assert FlutterBy.FLUTTER_INTEGRATION_TEXT_CONTAINING == '-flutter text containing'


class TestFlutterIntegrationDriver:
    @httpretty.activate
    def test_create_session(self):
        # Set flutter options
        flutterOptions = FlutterOptions()
        flutterOptions.flutter_system_port = 9999
        flutterOptions.flutter_enable_mock_camera = True
        flutterOptions.flutter_element_wait_timeout = 10000
        flutterOptions.flutter_server_launch_timeout = 120000

        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body='{ "value": {"sessionId": "session-id", "capabilities": {"deviceName": "Android Emulator"}} }',
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
        }
        driver = FlutterIntegrationDriver(SERVER_URL_BASE, options=flutterOptions.load_capabilities(desired_caps))

        request_json = json.loads(httpretty.HTTPretty.latest_requests[0].body.decode('utf-8'))
        assert request_json.get('capabilities') is not None
        assert request_json['capabilities']['alwaysMatch'] == {
            'platformName': 'Android',
            'appium:deviceName': 'Android Emulator',
            'appium:app': 'path/to/app',
            'appium:automationName': 'FlutterIntegration',
            'appium:flutterSystemPort': 9999,
            'appium:flutterEnableMockCamera': True,
            'appium:flutterElementWaitTimeout': 10000,
            'appium:flutterServerLaunchTimeout': 120000,
        }
        assert request_json.get('desiredCapabilities') is None
        assert driver.session_id == 'session-id'

    def test_timeout_options_are_returned_as_timedelta(self):
        flutterOptions = FlutterOptions()
        assert flutterOptions.flutter_element_wait_timeout is None
        assert flutterOptions.flutter_server_launch_timeout is None

        flutterOptions.flutter_element_wait_timeout = timedelta(seconds=10)
        flutterOptions.flutter_server_launch_timeout = 120000

        assert flutterOptions.flutter_element_wait_timeout == timedelta(seconds=10)
        assert flutterOptions.flutter_server_launch_timeout == timedelta(minutes=2)
        assert flutterOptions.to_capabilities()['appium:flutterElementWaitTimeout'] == 10000
        assert flutterOptions.to_capabilities()['appium:flutterServerLaunchTimeout'] == 120000


class PlatformDriver(WebDriver):
    """Stands for the UiAutomator2, XCUITest or Mac2 driver."""


class TestUnwrap:
    @pytest.fixture
    def flutter(self):
        with httpretty.enabled():
            httpretty.HTTPretty.latest_requests.clear()
            httpretty.register_uri(
                httpretty.POST,
                f'{SERVER_URL_BASE}/session',
                body='{ "value": {"sessionId": "flutter-session", "capabilities": {"platformName": "Android"}} }',
            )
            yield FlutterIntegrationDriver(
                SERVER_URL_BASE, options=FlutterOptions().load_capabilities({'platformName': 'Android'})
            )

    def test_the_platform_driver_shares_the_session_and_the_executor(self, flutter):
        requests_before = len(httpretty.HTTPretty.latest_requests)
        platform = flutter.unwrap(PlatformDriver)

        assert len(httpretty.HTTPretty.latest_requests) == requests_before  # no second session
        assert isinstance(platform, PlatformDriver)
        assert platform.session_id == flutter.session_id == 'flutter-session'
        assert platform.command_executor is flutter.command_executor
        assert platform.caps == flutter.caps

    def test_the_platform_driver_sends_its_commands_to_the_same_session(self, flutter):
        httpretty.register_uri(
            httpretty.GET, f'{SERVER_URL_BASE}/session/flutter-session/source', body='{"value": "<hierarchy/>"}'
        )

        assert flutter.unwrap(PlatformDriver).page_source == '<hierarchy/>'

    def test_every_call_creates_a_new_instance(self, flutter):
        assert flutter.unwrap(PlatformDriver) is not flutter.unwrap(PlatformDriver)

    def test_the_platform_driver_does_not_own_the_session(self, flutter):
        with pytest.raises(WebDriverException, match='quit the Flutter driver'):
            flutter.unwrap(PlatformDriver).quit()

        assert not any(r.method == 'DELETE' for r in httpretty.HTTPretty.latest_requests)
        httpretty.register_uri(httpretty.DELETE, f'{SERVER_URL_BASE}/session/flutter-session', body='{"value": null}')
        flutter.quit()
        assert any(r.method == 'DELETE' for r in httpretty.HTTPretty.latest_requests)

    def test_a_quit_driver_cannot_be_unwrapped(self, flutter):
        flutter.session_id = None

        with pytest.raises(WebDriverException, match='no active session'):
            flutter.unwrap(PlatformDriver)

    @pytest.mark.parametrize('not_a_driver', [dict, 'UiAutomator2Driver', None])
    def test_a_class_that_is_not_a_driver_is_rejected(self, flutter, not_a_driver):
        with pytest.raises(TypeError):
            flutter.unwrap(not_a_driver)


@pytest.mark.parametrize('module', ['appium.options.flutter_integration', 'appium.webdriver.extensions.flutter_integration'])
def test_old_locations_are_gone(module):
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module(module)
