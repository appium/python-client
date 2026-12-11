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

from typing_extensions import deprecated

from appium.webdriver.common.appiumby import AppiumBy, ByType

__all__ = ['UiAutomator2By']


class _AndroidUiAutomator:
    @deprecated('ANDROID_UIAUTOMATOR is deprecated. Use ANDROID_PREDICATE or ANDROID_CLASS_CHAIN for element lookup.')
    def __get__(self, instance: object, owner: type) -> ByType:
        return '-android uiautomator'


class UiAutomator2By(AppiumBy):
    """Locator strategies of the UiAutomator2 driver."""

    ANDROID_PREDICATE: ByType = '-android predicate string'
    """Match Android elements by a predicate such as ``text == 'Gallery'`` (UiAutomator2 10.2.0+)."""

    ANDROID_CLASS_CHAIN: ByType = '-android class chain'
    """Match a path in the Android accessibility tree such as ``**/android.widget.Button[2]`` (UiAutomator2 10.1.0+)."""

    ANDROID_UIAUTOMATOR = _AndroidUiAutomator()
    """Deprecated UiSelector strategy. Use ANDROID_PREDICATE or ANDROID_CLASS_CHAIN for element lookup."""
