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

__all__ = ['EspressoBy']


class EspressoBy(AppiumBy):
    """Locator strategies of the Espresso driver."""

    ANDROID_VIEWTAG: ByType = '-android viewtag'
    ANDROID_DATA_MATCHER: ByType = '-android datamatcher'
    ANDROID_VIEW_MATCHER: ByType = '-android viewmatcher'
    ANDROID_TEXT: ByType = 'text'
    """Match an element by its exact text in the Espresso driver's Espresso and Compose subdrivers."""
