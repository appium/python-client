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

from appium.drivers.flutter_integration import FlutterIntegrationDriver
from appium.drivers.flutter_integration.extensions.flutter_commands import FlutterCommand
from appium.webdriver.client_config import AppiumClientConfig
from appium_testkit.constants import SERVER_URL_BASE
from drivers.flutter_integration.tests.functional.helper.options import make_options


@pytest.fixture
def driver() -> Generator[FlutterIntegrationDriver, None, None]:
    """Create and configure Flutter driver for testing."""
    options = make_options()

    client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE)
    client_config.timeout = 600

    driver = FlutterIntegrationDriver(options=options, client_config=client_config)

    yield driver

    driver.quit()


@pytest.fixture
def flutter_command(driver: FlutterIntegrationDriver) -> FlutterCommand:
    """Create FlutterCommand instance for the driver."""
    return FlutterCommand(driver)
