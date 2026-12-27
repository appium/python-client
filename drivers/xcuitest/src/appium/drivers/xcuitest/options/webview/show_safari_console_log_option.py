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

from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['ShowSafariConsoleLogOption']

SHOW_SAFARI_CONSOLE_LOG = 'showSafariConsoleLog'


class ShowSafariConsoleLogOption(SupportsCapabilities):
    @property
    def show_safari_console_log(self) -> bool | None:
        """
        Whether to add Safari JavaScript console events to the Appium server
        log.
        """
        return self.get_capability(SHOW_SAFARI_CONSOLE_LOG)

    @show_safari_console_log.setter
    def show_safari_console_log(self, value: bool) -> None:
        """
        Set it to true in order to add Safari JavaScript console events to the
        Appium server log. Both true and false write the events into the
        safariConsole logs bucket. Since driver version 7.22 no console
        events are collected if it is unset. Earlier versions always collected
        them in that case, and false mimics that legacy behavior.
        """
        self.set_capability(SHOW_SAFARI_CONSOLE_LOG, value)
