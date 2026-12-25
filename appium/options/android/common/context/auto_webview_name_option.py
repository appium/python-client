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

AUTO_WEBVIEW_NAME = 'autoWebviewName'


class AutoWebviewNameOption(SupportsCapabilities):
    @property
    def auto_webview_name(self) -> str | None:
        """
        Custom name of the webview context to switch to.
        """
        return self.get_capability(AUTO_WEBVIEW_NAME)

    @auto_webview_name.setter
    def auto_webview_name(self, value: str) -> None:
        """
        Set the custom name of a webview context. It replaces the application package part of
        the default webview name, which is used by the autoWebview capability and when
        switching to the WEBVIEW context.
        """
        self.set_capability(AUTO_WEBVIEW_NAME, value)
