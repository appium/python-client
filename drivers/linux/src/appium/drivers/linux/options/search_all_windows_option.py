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

__all__ = ['SearchAllWindowsOption']

SEARCH_ALL_WINDOWS = 'searchAllWindows'


class SearchAllWindowsOption(SupportsCapabilities):
    @property
    def search_all_windows(self) -> bool | None:
        """
        Whether lookups cover all windows after a window switch.
        """
        return self.get_capability(SEARCH_ALL_WINDOWS)

    @search_all_windows.setter
    def search_all_windows(self, value: bool) -> None:
        """
        Set whether to search all windows after switch_to.window.
        By default lookups are limited to the current window.
        """
        self.set_capability(SEARCH_ALL_WINDOWS, value)
