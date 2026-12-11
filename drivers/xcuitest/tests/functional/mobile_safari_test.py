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

import pytest

from appium.drivers.xcuitest import XCUITestDriver
from appium.webdriver.client_config import AppiumClientConfig
from appium_testkit.constants import SERVER_URL_BASE
from drivers.xcuitest.tests.functional.helper.options import make_options

pytestmark = pytest.mark.functional  # needs a running Appium server


@pytest.fixture
def driver() -> Generator[XCUITestDriver, None, None]:
    """Create and configure Safari driver for testing."""
    options = make_options()
    options.bundle_id = 'com.apple.mobilesafari'
    options.native_web_tap = True
    options.safari_ignore_fraud_warning = True
    options.webview_connect_timeout = 100000

    client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE)
    client_config.timeout = 600
    driver = XCUITestDriver(options=options, client_config=client_config)

    # Fresh iOS 17.4 simulator may not show up the webview context with "safari"
    # after a fresh simlator instance creation.
    # Re-launch the process could be a workaround in my debugging.
    driver.terminate_app('com.apple.mobilesafari')
    driver.activate_app('com.apple.mobilesafari')

    yield driver

    driver.quit()


# reason: green path of the XCUITest driver (session, contexts, context switch on Mobile Safari)
@pytest.mark.green_path
def test_context(driver: XCUITestDriver) -> None:
    """Test Safari context switching."""
    contexts = driver.contexts
    assert contexts[0] == 'NATIVE_APP'
    assert contexts[1].startswith('WEBVIEW_')
    driver.switch_to.context(contexts[1])
    assert 'WEBVIEW_' in driver.current_context
