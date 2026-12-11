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
from typing import Any

from appium.drivers.xcuitest import XCUITestDriver, XCUITestOptions
from appium_testkit.mock_server import mock_session

_CAPABILITIES = {
    'device': 'iphone',
    'browserName': 'UICatalog',
    'sdkVersion': '11.4',
    'CFBundleIdentifier': 'com.example.apple-samplecode.UICatalog',
}
_DESIRED_CAPS = {
    'platformName': 'iOS',
    'deviceName': 'iPhone Simulator',
    'app': 'path/to/app',
    'automationName': 'XCUITest',
}


def ios_w3c_driver(**kwargs: Any) -> XCUITestDriver:
    """An XCUITest session against the mock server"""
    return mock_session(XCUITestDriver, XCUITestOptions().load_capabilities(_DESIRED_CAPS), _CAPABILITIES, **kwargs)


def ios_w3c_driver_with_extensions(extensions) -> XCUITestDriver:
    """An XCUITest session with the given extensions"""
    return ios_w3c_driver(extensions=extensions)
