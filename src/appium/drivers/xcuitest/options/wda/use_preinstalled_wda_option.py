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
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied.  See the License for the specific
# language governing permissions and limitations
# under the License.


from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['UsePreinstalledWdaOption']

USE_PREINSTALLED_WDA = 'usePreinstalledWDA'


class UsePreinstalledWdaOption(SupportsCapabilities):
    @property
    def use_preinstalled_wda(self) -> bool | None:
        """
        Whether to use a preinstalled WebDriverAgent.
        """
        return self.get_capability(USE_PREINSTALLED_WDA)

    @use_preinstalled_wda.setter
    def use_preinstalled_wda(self, value: bool) -> None:
        """
        Whether to use a preinstalled WebDriverAgent. If true, Appium will not
        build and install the WebDriverAgent, but will use an existing one.
        Defaults to false.
        """
        self.set_capability(USE_PREINSTALLED_WDA, value)
