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

__all__ = ['UseSystemExecutableOption']

USE_SYSTEM_EXECUTABLE = 'useSystemExecutable'


class UseSystemExecutableOption(SupportsCapabilities):
    @property
    def use_system_executable(self) -> bool | None:
        """
        Whether the chromedriver binary bundled with the driver is used.
        """
        return self.get_capability(USE_SYSTEM_EXECUTABLE)

    @use_system_executable.setter
    def use_system_executable(self, value: bool) -> None:
        """
        Set whether to use the chromedriver binary bundled with the Chromium driver. Mostly relevant for driver versions 1.3.35 or older.
        """
        self.set_capability(USE_SYSTEM_EXECUTABLE, value)
