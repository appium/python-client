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

__all__ = ['NativeWebTapStrictOption']

NATIVE_WEB_TAP_STRICT = 'nativeWebTapStrict'


class NativeWebTapStrictOption(SupportsCapabilities):
    @property
    def native_web_tap_strict(self) -> bool | None:
        """
        Whether to skip matching web view elements to native ones for native web
        taps.
        """
        return self.get_capability(NATIVE_WEB_TAP_STRICT)

    @native_web_tap_strict.setter
    def native_web_tap_strict(self, value: bool) -> None:
        """
        Set it to true in order to skip the additional logic that tries to match
        web view elements to native ones, and always use the coordinates
        transformation instead. It is advised to enable it together with the
        mobile: calibrateWebToRealCoordinatesTranslation extension. Setting it to
        true also turns native web taps on, even if nativeWebTap is not enabled.
        It has no effect once a mobile: startAutomationSession is active.
        Defaults to false.
        """
        self.set_capability(NATIVE_WEB_TAP_STRICT, value)
