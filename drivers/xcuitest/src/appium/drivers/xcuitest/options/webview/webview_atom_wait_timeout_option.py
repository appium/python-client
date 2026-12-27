# Licensed to the Software Freedom Conservancy (SFC) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The SFC licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

from datetime import timedelta

from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['WebviewAtomWaitTimeoutOption']

WEBVIEW_ATOM_WAIT_TIMEOUT = 'webviewAtomWaitTimeout'


class WebviewAtomWaitTimeoutOption(SupportsCapabilities):
    @property
    def webview_atom_wait_timeout(self) -> timedelta | None:
        """
        The time budget for any atom script that interacts with a web view.
        """
        value = self.get_capability(WEBVIEW_ATOM_WAIT_TIMEOUT)
        return None if value is None else timedelta(milliseconds=value)

    @webview_atom_wait_timeout.setter
    def webview_atom_wait_timeout(self, value: timedelta | int) -> None:
        """
        The time budget for any atom script that interacts with a web view or a
        Safari page. It also limits synchronous and asynchronous script
        execution, whatever the script timeout is. With mobile:
        startAutomationSession it only limits asynchronous script execution.
        The default value of 120000ms is used if the given one is zero or less.
        """
        self.set_capability(
            WEBVIEW_ATOM_WAIT_TIMEOUT, round(value.total_seconds() * 1000) if isinstance(value, timedelta) else value
        )
