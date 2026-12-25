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

DONT_STOP_APP_ON_RESET = 'dontStopAppOnReset'


class DontStopAppOnResetOption(SupportsCapabilities):
    @property
    def dont_stop_app_on_reset(self) -> bool | None:
        """
        Whether termination of the app under test is skipped.
        """
        return self.get_capability(DONT_STOP_APP_ON_RESET)

    @dont_stop_app_on_reset.setter
    def dont_stop_app_on_reset(self, value: bool) -> None:
        """
        Whether to skip termination of the app under test upon session deletion.
        UiAutomator2 driver only: termination is also skipped upon session start,
        in case the app is already running. If both noReset and shouldTerminateApp are true,
        UiAutomator2 still force-stops the app upon session deletion, even if this option
        is enabled.
        """
        self.set_capability(DONT_STOP_APP_ON_RESET, value)
