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

__all__ = ['DisableBuildCheckOption']

DISABLE_BUILD_CHECK = 'disableBuildCheck'


class DisableBuildCheckOption(SupportsCapabilities):
    @property
    def disable_build_check(self) -> bool | None:
        """
        Whether the driver/browser version match check is disabled.
        """
        return self.get_capability(DISABLE_BUILD_CHECK)

    @disable_build_check.setter
    def disable_build_check(self, value: bool) -> None:
        """
        Set whether to disable the check that requires the driver and the browser to have matching versions.
        """
        self.set_capability(DISABLE_BUILD_CHECK, value)
