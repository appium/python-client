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

__all__ = ['IntentOptionsOption']

INTENT_OPTIONS = 'intentOptions'


class IntentOptionsOption(SupportsCapabilities):
    @property
    def intent_options(self) -> dict[str, Any] | None:
        """
        Intent options.
        """
        return self.get_capability(INTENT_OPTIONS)

    @intent_options.setter
    def intent_options(self, value: dict[str, Any]) -> None:
        """
        The mapping of custom options for the intent that is going to be passed
        to the main app activity. Check
        https://appium.github.io/appium-espresso-driver/latest/reference/capabilities/#intentoptions
        for more details.
        """
        self.set_capability(INTENT_OPTIONS, value)
