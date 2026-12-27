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

__all__ = ['SafariAllowPopupsOption']

SAFARI_ALLOW_POPUPS = 'safariAllowPopups'


class SafariAllowPopupsOption(SupportsCapabilities):
    @property
    def safari_allow_popups(self) -> bool | None:
        """
        Whether JavaScript is allowed to open new windows in Safari.
        """
        return self.get_capability(SAFARI_ALLOW_POPUPS)

    @safari_allow_popups.setter
    def safari_allow_popups(self, value: bool) -> None:
        """
        Allow JavaScript to open new windows in Safari. The current setting is
        kept by default. Real devices are supported since driver version 7.9.0
        and need a new Safari instance to be launched on session startup for
        this to take effect.
        """
        self.set_capability(SAFARI_ALLOW_POPUPS, value)
