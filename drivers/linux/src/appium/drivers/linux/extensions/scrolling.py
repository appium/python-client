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

from typing_extensions import Self

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts
from appium.webdriver.webelement import WebElement

from ._common import without_none

__all__ = ['Scrolling']


class Scrolling(CanExecuteScripts):
    def scroll_by(
        self,
        delta_x: int = 0,
        delta_y: int = 0,
        *,
        element: WebElement | None = None,
        x: int = 0,
        y: int = 0,
        duration_ms: int = 0,
    ) -> Self:
        """Scrolls with the mouse wheel.

        Args:
            delta_x: Pixels to scroll to the right; negative to the left
            delta_y: Pixels to scroll down; negative up
            element: The element whose center `x` and `y` count from; without it they count from the top-left corner
                of the current window content, where often nothing scrolls
            x: Horizontal pointer offset from that origin
            y: Vertical pointer offset from that origin
            duration_ms: How long the scroll takes
        """
        args = without_none(
            elementId=element.id if element else None,
            x=x,
            y=y,
            deltaX=delta_x,
            deltaY=delta_y,
            duration=duration_ms,
        )
        self.execute_script('linux: scroll', args)
        return self
