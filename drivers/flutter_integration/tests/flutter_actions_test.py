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

import base64
import os
from pathlib import Path

import httpretty
import pytest

from appium.drivers.flutter_integration.extensions.flutter_commands import FlutterCommand
from appium.drivers.flutter_integration.extensions.flutter_finder import FlutterFinder
from appium.drivers.flutter_integration.extensions.scroll_directions import ScrollDirection
from appium.webdriver.webelement import WebElement as AppiumWebElement
from appium_testkit.mock_server import appium_command, get_httpretty_request_body
from drivers.flutter_integration.tests.helper import flutter_w3c_driver


class TestFlutterActions:
    @httpretty.activate
    def test_double_click(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        element = AppiumWebElement(driver, 'element_id')
        flutter.perform_double_click(element, (10, 20))

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: doubleClick'
        assert list(arguments['origin'].values())[0] == 'element_id'
        assert arguments['offset'] == {'x': 10, 'y': 20}

    @httpretty.activate
    def test_long_press(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))

        flutter.perform_long_press(AppiumWebElement(driver, 'element_id'), (5, 6))

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: longPress'
        assert list(arguments['origin'].values())[0] == 'element_id'
        assert arguments['offset'] == {'x': 5, 'y': 6}

    @httpretty.activate
    def test_long_press_without_offset_sends_no_offset(self):
        driver = flutter_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'))

        FlutterCommand(driver).perform_long_press(AppiumWebElement(driver, 'element_id'))

        assert 'offset' not in get_httpretty_request_body(httpretty.last_request())['args'][0]

    @httpretty.activate
    def test_execute_flutter_command_prefixes_the_script_and_returns_the_value(self):
        driver = flutter_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'), body='{"value": [1, 2]}')

        assert FlutterCommand(driver).execute_flutter_command('myCommand', {'a': 1}) == [1, 2]

        assert get_httpretty_request_body(httpretty.last_request()) == {'script': 'flutter: myCommand', 'args': [{'a': 1}]}

    @httpretty.activate
    def test_drag_and_drop(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        drag_element = AppiumWebElement(driver, 'element_id1')
        drop_element = AppiumWebElement(driver, 'element_id2')
        flutter.perform_drag_and_drop(drag_element, drop_element)

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: dragAndDrop'
        assert list(arguments['source'].values())[0] == 'element_id1'
        assert list(arguments['target'].values())[0] == 'element_id2'

    @httpretty.activate
    def test_scroll_till_visible(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        finder = FlutterFinder.by_key('message_field')
        flutter.scroll_till_visible(finder)

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        expected_arguments = {
            'finder': {'using': '-flutter key', 'value': 'message_field'},
            'scrollDirection': 'down',
        }
        assert request_body['script'] == 'flutter: scrollTillVisible'
        assert arguments == expected_arguments

    @pytest.mark.parametrize(
        ('scroll_direction', 'expected_value'),
        [(ScrollDirection.LEFT, 'left'), (ScrollDirection.RIGHT, 'right')],
    )
    @httpretty.activate
    def test_scroll_till_visible_horizontally(self, scroll_direction, expected_value):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        finder = FlutterFinder.by_key('message_field')
        flutter.scroll_till_visible(finder, scroll_direction)

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: scrollTillVisible'
        assert arguments == {
            'finder': {'using': '-flutter key', 'value': 'message_field'},
            'scrollDirection': expected_value,
        }

    @httpretty.activate
    def test_scroll_till_visible_with_kwargs(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        finder = FlutterFinder.by_key('message_field')
        scroll_params = {
            'scrollView': FlutterFinder.by_type('Scrollable').to_dict(),
            'delta': 30,
            'maxScrolls': 30,
            'settleBetweenScrollsTimeout': 5000,
            'dragDuration': 35,
        }
        flutter.scroll_till_visible(finder, ScrollDirection.UP, **scroll_params)

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: scrollTillVisible'
        expected_arguments = {
            'finder': {'using': '-flutter key', 'value': 'message_field'},
            'scrollView': {'using': '-flutter type', 'value': 'Scrollable'},
            'scrollDirection': 'up',
            'dragDuration': 35,
            'settleBetweenScrollsTimeout': 5000,
            'maxScrolls': 30,
            'delta': 30,
        }
        assert arguments == expected_arguments

    @httpretty.activate
    def test_scroll_till_visible_with_scroll_view_finder(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        finder = FlutterFinder.by_key('message_field')
        flutter.scroll_till_visible(finder, scrollView=FlutterFinder.by_key('message_list'))

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: scrollTillVisible'
        assert arguments == {
            'finder': {'using': '-flutter key', 'value': 'message_field'},
            'scrollView': {'using': '-flutter key', 'value': 'message_list'},
            'scrollDirection': 'down',
        }

    @httpretty.activate
    def test_inject_mock_image_with_file(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        success_qr_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'file', 'success_qr.png')
        base64_encoded_image = base64.b64encode(Path(success_qr_file_path).read_bytes()).decode('utf-8')
        flutter.inject_mock_image(success_qr_file_path)

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: injectImage'
        assert arguments == {'base64Image': base64_encoded_image}

    @httpretty.activate
    def test_activate_injected_image(self):
        driver = flutter_w3c_driver()
        flutter = FlutterCommand(driver)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/execute/sync'),
        )

        flutter.activate_injected_image('213476478')

        request_body = get_httpretty_request_body(httpretty.last_request())
        arguments = request_body['args'][0]
        assert request_body['script'] == 'flutter: activateInjectedImage'
        assert arguments == {'imageId': '213476478'}
