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

from appium.webdriver.common.appiumby import AppiumBy, ByType

__all__ = ['FlutterBy']


class FlutterBy(AppiumBy):
    """Locator strategies of the Flutter integration driver.

    See https://github.com/AppiumTestDistribution/appium-flutter-integration-driver
    """

    FLUTTER_INTEGRATION_SEMANTICS_LABEL: ByType = '-flutter semantics label'
    FLUTTER_INTEGRATION_TYPE: ByType = '-flutter type'
    FLUTTER_INTEGRATION_KEY: ByType = '-flutter key'
    FLUTTER_INTEGRATION_TEXT: ByType = '-flutter text'
    FLUTTER_INTEGRATION_TEXT_CONTAINING: ByType = '-flutter text containing'
