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

from typing import Any, Generic, TypeVar

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts
from appium.webdriver.webelement import WebElement

from .finder import flutter_element
from .mixin import FlutterMixin

__all__ = ['FlutterPlugin']

D = TypeVar('D', bound=CanExecuteScripts)


class FlutterPlugin(FlutterMixin, Generic[D]):
    """Client of the Appium Flutter plugin wrapping the driver of a session that opted in with `appium:flutter`.

    Usage:
        | flutter = FlutterPlugin(driver)
        | finder = FlutterFinder().by_value_key('increment')
        | flutter.wait_for(finder, 10000)
        | flutter.element(finder).click()
    """

    def __init__(self, driver: D) -> None:
        self.driver = driver

    def element(self, finder: str) -> WebElement:
        """The element of a finder in the `FLUTTER` context, see `flutter_element`."""
        return flutter_element(self.driver, finder)

    def pin_script(self, script: str, script_key: Any | None = None) -> Any:
        return self.driver.pin_script(script, script_key)

    def unpin(self, script_key: Any) -> None:
        self.driver.unpin(script_key)

    def get_pinned_scripts(self) -> list[str]:
        return self.driver.get_pinned_scripts()

    def execute_script(self, script: str, *args: Any) -> Any:
        return self.driver.execute_script(script, *args)

    def execute_async_script(self, script: str, *args: Any) -> Any:
        return self.driver.execute_async_script(script, *args)
