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

from typing import Any

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

from ._common import without_none

__all__ = ['Webviews']


class Webviews(CanExecuteScripts):
    def get_context_details(self, wait_for_webview_ms: int | None = None) -> list[dict[str, Any]]:
        """Lists the contexts with the details of each web view; needs the `webview_enabled` option.

        Args:
            wait_for_webview_ms: How long to wait for a web view to appear

        Returns:
            Per context: `id` (`NATIVE_APP` or `WEBVIEW_<id>`) and, for a web view, `title`, `url` and so on
        """
        return self.execute_script('linux: getContexts', without_none(waitForWebviewMs=wait_for_webview_ms))
