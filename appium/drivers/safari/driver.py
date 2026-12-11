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

from appium.webdriver.webdriver import WebDriver

from .extensions.screen_record import ScreenRecord

__all__ = ['SafariDriver']


class SafariDriver(WebDriver, ScreenRecord):
    """WebDriver client for the Appium Safari driver (https://github.com/appium/appium-safari-driver)."""
