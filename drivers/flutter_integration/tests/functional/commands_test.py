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

import os
from typing import TYPE_CHECKING

import pytest

from appium.drivers.flutter_integration import FlutterBy
from appium.drivers.flutter_integration.extensions.flutter_finder import FlutterFinder
from appium.drivers.flutter_integration.extensions.scroll_directions import ScrollDirection

if TYPE_CHECKING:
    from appium.drivers.flutter_integration.extensions.flutter_commands import FlutterCommand
    from appium.webdriver.webdriver import WebDriver

pytestmark = pytest.mark.functional  # needs a running Appium server


def _open_screen(driver: 'WebDriver', flutter_command: 'FlutterCommand', screen_name: str) -> None:
    """Helper function to open a specific screen in the Flutter app."""
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT, 'Login').click()
    element = flutter_command.scroll_till_visible(FlutterFinder.by_text(screen_name))
    element.click()


# reason: green path of the Flutter driver (session, find, scroll, click)
@pytest.mark.green_path
def test_scroll_till_visible_command(driver: 'WebDriver', flutter_command: 'FlutterCommand') -> None:
    """Test Flutter scroll till visible command."""
    _open_screen(driver, flutter_command, 'Vertical Swiping')

    java_text_finder = FlutterFinder.by_text('Java')
    protractor_text_finder = FlutterFinder.by_text('Protractor')

    first_element = flutter_command.scroll_till_visible(java_text_finder)
    assert first_element.get_attribute('displayed') == 'true'

    second_element = flutter_command.scroll_till_visible(protractor_text_finder)
    assert second_element.get_attribute('displayed') == 'true'
    assert first_element.get_attribute('displayed') == 'false'

    first_element = flutter_command.scroll_till_visible(java_text_finder, ScrollDirection.UP)
    assert second_element.get_attribute('displayed') == 'false'
    assert first_element.get_attribute('displayed') == 'true'


# reason: the client encodes the image files itself and drives the injected-image commands
@pytest.mark.client_owned
def test_camera_mocking(driver: 'WebDriver', flutter_command: 'FlutterCommand') -> None:
    """Test Flutter camera mocking functionality."""
    _open_screen(driver, flutter_command, 'Image Picker')

    success_qr_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'file', 'success_qr.png')
    second_qr_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'file', 'second_qr.png')

    image_id = flutter_command.inject_mock_image(success_qr_file_path)
    flutter_command.inject_mock_image(second_qr_file_path)
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_KEY, 'capture_image').click()
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT, 'PICK').click()
    assert driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT, 'SecondInjectedImage').is_displayed() == True

    flutter_command.activate_injected_image(image_id)
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_KEY, 'capture_image').click()
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT, 'PICK').click()
    assert driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT, 'Success!').is_displayed() == True
