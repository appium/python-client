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
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from appium import webdriver
from appium.webdriver.client_config import AppiumClientConfig
from test.helpers.constants import SERVER_URL_BASE

from .helper.options import make_options

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver


@pytest.fixture
def driver() -> Generator['WebDriver', None, None]:
    """Create and configure Safari driver for testing."""
    options = make_options()
    options.bundle_id = 'com.apple.mobilesafari'
    options.native_web_tap = True
    options.safari_ignore_fraud_warning = True
    options.webview_connect_timeout = 100000

    client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE)
    client_config.timeout = 600
    driver = webdriver.Remote(options=options, client_config=client_config)

    with driver:
        # A fresh iOS 17.4 simulator may not expose the webview until Safari restarts.
        driver.terminate_app('com.apple.mobilesafari')
        driver.activate_app('com.apple.mobilesafari')
        yield driver


def _webview_context(driver: 'WebDriver') -> str | None:
    contexts = driver.contexts
    assert contexts[0] == 'NATIVE_APP'
    return next((context for context in contexts if context.startswith('WEBVIEW_')), None)


def test_context_and_navigation(driver: 'WebDriver') -> None:
    """Switch to the Safari webview and navigate without relying on an external site."""
    wait = WebDriverWait(driver, 10)
    webview = wait.until(_webview_context, 'Safari did not expose a webview')
    driver.switch_to.context(webview)
    assert driver.current_context == webview

    driver.get('data:text/html,<title>Appium</title>')
    wait.until(EC.title_is('Appium'), 'Safari did not load the test page')
