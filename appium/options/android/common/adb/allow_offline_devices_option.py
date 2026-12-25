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

ALLOW_OFFLINE_DEVICES = 'allowOfflineDevices'


class AllowOfflineDevicesOption(SupportsCapabilities):
    @property
    def allow_offline_devices(self) -> bool | None:
        """
        Whether offline devices are included in the list of devices returned by ADB.
        """
        return self.get_capability(ALLOW_OFFLINE_DEVICES)

    @allow_offline_devices.setter
    def allow_offline_devices(self, value: bool) -> None:
        """
        Whether to include offline devices in the list of devices returned by ADB.
        false by default.
        """
        self.set_capability(ALLOW_OFFLINE_DEVICES, value)
