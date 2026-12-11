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

__all__ = ['VerboseOption']

VERBOSE = 'verbose'


class VerboseOption(SupportsCapabilities):
    @property
    def verbose(self) -> bool | None:
        """
        Whether chromedriver/msedgedriver output is forwarded to the Appium server log.
        """
        return self.get_capability(VERBOSE)

    @verbose.setter
    def verbose(self, value: bool) -> None:
        """
        Set whether to forward chromedriver/msedgedriver stdout and stderr to the Appium server debug log.
        """
        self.set_capability(VERBOSE, value)
