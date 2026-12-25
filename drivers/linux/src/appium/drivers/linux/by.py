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

__all__ = ['LinuxBy']


class LinuxBy(AppiumBy):
    """Locator strategies of the Linux driver."""

    LINUX_PREDICATE: ByType = '-linux predicate string'
    """Match the element properties with a predicate, for example `role == 'button'`."""
    LINUX_CLASS_CHAIN: ByType = '-linux class chain'
    """Match a chain of role names with predicates and indexes, for example `**/frame/button[1]`."""
