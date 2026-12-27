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

from typing import Any

from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['SafariGlobalPreferencesOption']

SAFARI_GLOBAL_PREFERENCES = 'safariGlobalPreferences'


class SafariGlobalPreferencesOption(SupportsCapabilities):
    @property
    def safari_global_preferences(self) -> dict[str, Any] | None:
        """
        Mobile Safari preferences to change on session startup.
        """
        return self.get_capability(SAFARI_GLOBAL_PREFERENCES)

    @safari_global_preferences.setter
    def safari_global_preferences(self, value: dict[str, Any]) -> None:
        """
        Mobile Safari preferences to change on session startup, for example
        {'ShowTabBar': 0, 'WarnAboutFraudulentWebsites': 0}. See the mobile:
        updateSafariPreferences extension for more details on the value types.
        Real devices are supported since driver version 7.9.0 and need a new
        Safari instance to be launched on session startup for this to take
        effect.
        """
        self.set_capability(SAFARI_GLOBAL_PREFERENCES, value)
