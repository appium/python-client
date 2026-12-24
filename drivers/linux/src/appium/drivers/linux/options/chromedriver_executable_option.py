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


from os import PathLike, fspath

from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['ChromedriverExecutableOption']

CHROMEDRIVER_EXECUTABLE = 'chromedriverExecutable'


class ChromedriverExecutableOption(SupportsCapabilities):
    @property
    def chromedriver_executable(self) -> str | None:
        """
        Path of the Chromedriver that drives the web views.
        """
        return self.get_capability(CHROMEDRIVER_EXECUTABLE)

    @chromedriver_executable.setter
    def chromedriver_executable(self, value: str | PathLike) -> None:
        """
        Set the path of the Chromedriver on the server. Takes priority over
        chromedriver_executable_dir.
        """
        self.set_capability(CHROMEDRIVER_EXECUTABLE, fspath(value))
