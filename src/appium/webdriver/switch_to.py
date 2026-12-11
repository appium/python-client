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


from typing import TYPE_CHECKING

from selenium.webdriver.remote.switch_to import SwitchTo
from typing_extensions import Self

from .appium_command import AppiumCommand

if TYPE_CHECKING:
    from .webelement import WebElement as AppiumWebElement

__all__ = ['AppiumSwitchTo']


class AppiumSwitchTo(SwitchTo):
    if TYPE_CHECKING:

        @property
        def active_element(self) -> AppiumWebElement: ...

    def context(self, context_name: str | None) -> Self:
        """Sets the context for the current session.
        Passing `None` is equal to switching to native context.

        Args:
            context_name: The name of the context to switch to.

        Usage:
            driver.switch_to.context('WEBVIEW_1')
        """
        self._driver.execute(AppiumCommand.SWITCH_TO_CONTEXT, {'name': context_name})
        return self
