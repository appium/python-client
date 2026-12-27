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

__all__ = ['SendKeyStrategyOption']

SEND_KEY_STRATEGY = 'sendKeyStrategy'


class SendKeyStrategyOption(SupportsCapabilities):
    @property
    def send_key_strategy(self) -> str | None:
        """
        Strategy used to type text in a web context.
        """
        return self.get_capability(SEND_KEY_STRATEGY)

    @send_key_strategy.setter
    def send_key_strategy(self, value: str) -> None:
        """
        If set to oneByOne then each character of the given string is typed in
        serial order while sending keys in a web context. This helps if a JS
        framework (like React) updates the view for each input. The whole string
        is typed at once if any other value or no value is provided. It has no
        effect once a mobile: startAutomationSession is active.
        """
        self.set_capability(SEND_KEY_STRATEGY, value)
