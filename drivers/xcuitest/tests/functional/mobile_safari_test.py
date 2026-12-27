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

import threading
from collections.abc import Generator
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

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

    with driver:
        # A fresh iOS 17.4 simulator may not expose the webview until Safari restarts.
        driver.terminate_app('com.apple.mobilesafari')
        driver.activate_app('com.apple.mobilesafari')
        yield driver


@pytest.fixture
def page_url(tmp_path: Path) -> Generator[str, None, None]:
    (tmp_path / 'index.html').write_text('<title>Appium</title>', encoding='utf-8')
    handler = partial(SimpleHTTPRequestHandler, directory=tmp_path)
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/'
        finally:
            server.shutdown()
            thread.join()


def _webview_context(driver: XCUITestDriver) -> str | None:
    contexts = driver.contexts
    assert contexts[0] == 'NATIVE_APP'
    return next((context for context in contexts if context.startswith('WEBVIEW_')), None)


# reason: green path of the XCUITest driver (session, context switch and navigation in Mobile Safari)
@pytest.mark.green_path
def test_context_and_navigation(driver: XCUITestDriver, page_url: str) -> None:
    """Switch to the Safari webview and navigate without relying on an external site."""
    webview = WebDriverWait(driver, 10).until(_webview_context, 'Safari did not expose a webview')
    driver.switch_to.context(webview)
    assert driver.current_context == webview

    driver.get(page_url)
    # Allow another poll if the first title request takes over 10s on a cold simulator.
    WebDriverWait(driver, 30).until(EC.title_is('Appium'), 'Safari did not load the test page')
