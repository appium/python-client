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

__all__ = ['IgnoredWebviewBundleIdsOption']

IGNORED_WEBVIEW_BUNDLE_IDS = 'ignoredWebviewBundleIds'


class IgnoredWebviewBundleIdsOption(SupportsCapabilities):
    @property
    def ignored_webview_bundle_ids(self) -> list[str] | None:
        """
        Bundle identifiers to exclude from webview context detection.
        """
        return self.get_capability(IGNORED_WEBVIEW_BUNDLE_IDS)

    @ignored_webview_bundle_ids.setter
    def ignored_webview_bundle_ids(self, value: list[str]) -> None:
        """
        Bundle identifiers to exclude from webview context detection. Useful
        when iOS system processes (e.g. com.apple.amsengagementd) appear in the
        Web Inspector but are not real webviews, which causes unnecessary retry
        delays while fetching contexts. Defaults to [].
        """
        self.set_capability(IGNORED_WEBVIEW_BUNDLE_IDS, value)
