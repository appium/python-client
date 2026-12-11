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

from typing import TypeAlias

from selenium.webdriver.common.by import By

__all__ = ['AppiumBy', 'ByType']

ByType: TypeAlias = str
"""A locator strategy name. Open on purpose: drivers and plugins define their own."""


class AppiumBy(By):
    """Cross-platform Appium locator strategies for use with find_element and find_elements.

    Driver- and plugin-specific strategies live in the driver's own ``*By`` class
    (e.g. ``UiAutomator2By``), which extends this class. Use :meth:`of` to name a
    strategy that has no constant.
    """

    ACCESSIBILITY_ID: ByType = 'accessibility id'

    @staticmethod
    def of(strategy: str) -> ByType:
        """Return the given locator strategy name after checking it is a non-empty string.

        Example:
            ``driver.find_element(AppiumBy.of('-my strategy'), 'value')``
        """
        if not isinstance(strategy, str) or not strategy.strip():
            raise ValueError('The locator strategy must be a non-empty string')
        return strategy
