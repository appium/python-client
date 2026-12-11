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

__all__ = ['SafariInitialUrlOption']

SAFARI_INITIAL_URL = 'safariInitialUrl'


class SafariInitialUrlOption(SupportsCapabilities):
    @property
    def safari_initial_url(self) -> str | None:
        """
        The initial safari url.
        """
        return self.get_capability(SAFARI_INITIAL_URL)

    @safari_initial_url.setter
    def safari_initial_url(self, value: str) -> None:
        """
        Set initial safari url, default is a local welcome page.
        """
        self.set_capability(SAFARI_INITIAL_URL, value)
