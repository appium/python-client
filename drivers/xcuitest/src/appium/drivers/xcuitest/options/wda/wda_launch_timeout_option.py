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

__all__ = ['WdaLaunchTimeoutOption']

WDA_LAUNCH_TIMEOUT = 'wdaLaunchTimeout'


class WdaLaunchTimeoutOption(SupportsCapabilities):
    @property
    def wda_launch_timeout(self) -> timedelta | None:
        """
        Maximum timeout to wait until WDA is listening.
        """
        value = self.get_capability(WDA_LAUNCH_TIMEOUT)
        return None if value is None else timedelta(milliseconds=value)

    @wda_launch_timeout.setter
    def wda_launch_timeout(self, value: timedelta | int) -> None:
        """
        Timeout to wait for WebDriverAgent to be pingable,
        after its building is finished. Defaults to 60000ms.
        """
        self.set_capability(WDA_LAUNCH_TIMEOUT, round(value.total_seconds() * 1000) if isinstance(value, timedelta) else value)
