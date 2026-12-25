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

from typing_extensions import Self

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

__all__ = ['Clipboard']


class Clipboard(CanExecuteScripts):
    def set_clipboard_text(self, text: str) -> Self:
        """Sets the text of the clipboard of the desktop session."""
        content = base64.b64encode(text.encode('utf-8')).decode('ascii')
        self.execute_script('linux: setClipboard', {'content': content})
        return self

    def get_clipboard_text(self) -> str:
        """Returns the text of the clipboard; an empty string if it holds no text."""
        return base64.b64decode(self.execute_script('linux: getClipboard')).decode('utf-8')
