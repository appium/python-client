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

from collections.abc import Generator
from typing import TYPE_CHECKING

import pytest

from appium import webdriver
from appium.webdriver.client_config import AppiumClientConfig
from appium.webdriver.common.appiumby import AppiumBy
from appium_testkit.constants import SERVER_URL_BASE
from drivers.uiautomator2.tests.functional.options import make_options

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver


@pytest.fixture
def driver() -> Generator['WebDriver', None, None]:
    """Create and configure Chrome driver for testing."""
    client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE)
    client_config.timeout = 600
    options = make_options()
    options.browser_name = 'Chrome'
    driver = webdriver.Remote(SERVER_URL_BASE, options=options, client_config=client_config)

    yield driver

    driver.quit()


def test_find_single_element(driver: 'WebDriver') -> None:
    """Test finding a single element in Chrome browser."""
    e = driver.find_element(by=AppiumBy.XPATH, value='//body')
    assert e.text == ''

    # Chrome browser's default page
    assert '<html><head></head><body></body></html>' in driver.page_source


def test_attach_to_existing_session(driver: 'WebDriver') -> None:
    driver.implicitly_wait(1)
    attached = webdriver.Remote.attach_to(driver.session_id, SERVER_URL_BASE)

    assert attached.timeouts.implicit_wait == 1
    attached.implicitly_wait(3)
    assert driver.timeouts.implicit_wait == 3
