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

ENABLE_WEBVIEW_DETAILS_COLLECTION = 'enableWebviewDetailsCollection'


class EnableWebviewDetailsCollectionOption(SupportsCapabilities):
    @property
    def enable_webview_details_collection(self) -> bool | None:
        """
        Whether extended webview information is retrieved via DevTools.
        """
        return self.get_capability(ENABLE_WEBVIEW_DETAILS_COLLECTION)

    @enable_webview_details_collection.setter
    def enable_webview_details_collection(self, value: bool) -> None:
        """
        Whether to retrieve extended webview information via DevTools. Enabling this capability
        improves detection of the required Chromedriver version. true by default.
        """
        self.set_capability(ENABLE_WEBVIEW_DETAILS_COLLECTION, value)
