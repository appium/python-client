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
from appium.drivers.uiautomator2 import UiAutomator2Driver, UiAutomator2Options
from appium_testkit.mock_server import mock_session

_CAPABILITIES = {
    'platform': 'LINUX',
    'desired': {
        'platformName': 'Android',
        'automationName': 'uiautomator2',
        'platformVersion': '7.1.1',
        'deviceName': 'Android Emulator',
        'app': '/test/apps/ApiDemos-debug.apk',
    },
    'platformName': 'Android',
    'automationName': 'uiautomator2',
    'platformVersion': '7.1.1',
    'deviceName': 'emulator-5554',
    'app': '/test/apps/ApiDemos-debug.apk',
    'deviceUDID': 'emulator-5554',
    'appPackage': 'io.appium.android.apis',
    'appWaitPackage': 'io.appium.android.apis',
    'appActivity': 'io.appium.android.apis.ApiDemos',
    'appWaitActivity': 'io.appium.android.apis.ApiDemos',
}
_DESIRED_CAPS = {
    'platformName': 'Android',
    'deviceName': 'Android Emulator',
    'app': 'path/to/app',
    'automationName': 'UIAutomator2',
}


def android_w3c_driver() -> UiAutomator2Driver:
    """A UiAutomator2 session against the mock server"""
    return mock_session(UiAutomator2Driver, UiAutomator2Options().load_capabilities(_DESIRED_CAPS), _CAPABILITIES)
