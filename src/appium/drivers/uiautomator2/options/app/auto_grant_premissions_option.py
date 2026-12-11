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

__all__ = ['AutoGrantPermissionsOption']

AUTO_GRANT_PERMISSIONS = 'autoGrantPermissions'


class AutoGrantPermissionsOption(SupportsCapabilities):
    @property
    def auto_grant_permissions(self) -> bool | None:
        """
        Whether to grant all the requested application permissions
        automatically when a test starts.
        """
        return self.get_capability(AUTO_GRANT_PERMISSIONS)

    @auto_grant_permissions.setter
    def auto_grant_permissions(self, value: bool) -> None:
        """
        Whether to grant all the requested application permissions
        automatically when a test starts(true). false by default.
        """
        self.set_capability(AUTO_GRANT_PERMISSIONS, value)
