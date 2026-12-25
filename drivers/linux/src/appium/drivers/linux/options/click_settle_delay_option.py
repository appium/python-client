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

__all__ = ['ClickSettleDelayOption']

CLICK_SETTLE_DELAY = 'clickSettleDelay'


class ClickSettleDelayOption(SupportsCapabilities):
    @property
    def click_settle_delay(self) -> timedelta | None:
        """
        Duration to wait after each click.
        """
        value = self.get_capability(CLICK_SETTLE_DELAY)
        return None if value is None else timedelta(milliseconds=value)

    @click_settle_delay.setter
    def click_settle_delay(self, value: timedelta | int) -> None:
        """
        Set the duration to wait after each click, as a timedelta or a number of
        milliseconds. Prefer explicit waits. Zero by default.
        """
        self.set_capability(CLICK_SETTLE_DELAY, round(value.total_seconds() * 1000) if isinstance(value, timedelta) else value)
