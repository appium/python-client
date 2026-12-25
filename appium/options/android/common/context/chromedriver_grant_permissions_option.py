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

CHROMEDRIVER_GRANT_PERMISSIONS = 'chromedriverGrantPermissions'


class ChromedriverGrantPermissionsOption(SupportsCapabilities):
    @property
    def chromedriver_grant_permissions(self) -> bool | None:
        """
        Whether runtime permissions are granted to the Chrome/webview package.
        """
        return self.get_capability(CHROMEDRIVER_GRANT_PERMISSIONS)

    @chromedriver_grant_permissions.setter
    def chromedriver_grant_permissions(self, value: bool) -> None:
        """
        Whether to automatically grant all requested runtime permissions for the
        Chrome/webview package, so that the session is not interrupted by any native runtime
        permission dialogs. false by default.
        """
        self.set_capability(CHROMEDRIVER_GRANT_PERMISSIONS, value)
