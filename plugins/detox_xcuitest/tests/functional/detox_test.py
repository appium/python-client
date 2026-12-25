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
from collections.abc import Iterator

import pytest

from appium import webdriver
from appium.options.common import AppiumOptions
from appium.plugins.detox_xcuitest import DetoxBy, DetoxConfig, DetoxContext, DetoxXcuitestPlugin
from appium.webdriver.common.appiumby import AppiumBy

# reason: green path of the Detox plugin (context, find, gesture) against a real simulator
pytestmark = [pytest.mark.functional, pytest.mark.green_path]

APP = 'https://github.com/appium/VodQAReactNative/releases/download/v1.2.3/VodQAReactNative-simulator-release.zip'


@pytest.fixture
def driver() -> Iterator[webdriver.Remote]:
    capabilities = {
        'platformName': 'iOS',
        'appium:automationName': 'XCUITest',
        'appium:deviceName': os.getenv('IPHONE_MODEL') or 'iPhone 17',
        'appium:platformVersion': os.getenv('IOS_VERSION') or '26.0',
        'appium:app': APP,
        'appium:isHeadless': True,
        'appium:wdaLaunchTimeout': 240000,
        'appium:detox': DetoxConfig(connect_timeout=120000).to_dict(),
    }
    if local_prebuilt_wda := os.getenv('LOCAL_PREBUILT_WDA'):
        capabilities['appium:usePreinstalledWDA'] = True
        capabilities['appium:prebuiltWDAPath'] = local_prebuilt_wda

    server = os.getenv('APPIUM_SERVER_URL') or 'http://127.0.0.1:4723'
    driver = webdriver.Remote(server, options=AppiumOptions().load_capabilities(capabilities))
    yield driver
    driver.quit()


def test_gesture_in_the_detox_context(driver):
    detox = DetoxXcuitestPlugin(driver)
    driver.switch_to.context(DetoxContext.DETOX)
    driver.implicitly_wait(10)

    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login').click()
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'doubleTap').click()
    detox.detox_multi_tap(driver.find_element(DetoxBy.PREDICATE, "id == 'doubleTapMe'"), 2)
    assert detox.detox_status()

    # alerts are XCUITest's job
    driver.switch_to.context(DetoxContext.NATIVE_APP)
    assert 'Double tap successful' in driver.switch_to.alert.text
