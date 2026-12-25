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

import base64
from typing import Any

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

from ._common import without_none

__all__ = ['Displays']


class Displays(CanExecuteScripts):
    def list_displays(self) -> list[dict[str, Any]]:
        """Lists the monitors ordered by position.

        Returns:
            Per monitor: `id`, `name`, `rect` (logical pixels), `pixelWidth`, `pixelHeight`, `scale` and `primary`
        """
        return self.execute_script('linux: listDisplays')

    def get_display_screenshots(self, display_id: str | None = None) -> list[dict[str, Any]]:
        """Takes a screenshot of each display, or of the given one.

        Returns:
            Per display: `id`, `primary` and `payload`, a base64 PNG
        """
        return self.execute_script('linux: screenshots', without_none(displayId=display_id))

    def get_window_screenshot_as_png(self) -> bytes:
        """Takes a screenshot of the current window with its decorations."""
        return base64.b64decode(self.execute_script('linux: windowScreenshot'))
