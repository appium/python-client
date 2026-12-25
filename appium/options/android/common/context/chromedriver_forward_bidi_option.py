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

CHROMEDRIVER_FORWARD_BIDI = 'chromedriverForwardBiDi'


class ChromedriverForwardBidiOption(SupportsCapabilities):
    @property
    def chromedriver_forward_bidi(self) -> bool | None:
        """
        Whether the Chromedriver BiDi web socket is forwarded to the driver web socket.
        """
        return self.get_capability(CHROMEDRIVER_FORWARD_BIDI)

    @chromedriver_forward_bidi.setter
    def chromedriver_forward_bidi(self, value: bool) -> None:
        """
        Whether to automatically forward the Chromedriver BiDi web socket to the driver web
        socket. This allows sending browser-specific BiDi commands in a webview context.
        Requires the webSocketUrl capability to be true. false by default.
        """
        self.set_capability(CHROMEDRIVER_FORWARD_BIDI, value)
