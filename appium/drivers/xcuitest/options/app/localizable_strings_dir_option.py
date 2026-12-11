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

__all__ = ['LocalizableStringsDirOption']

LOCALIZABLE_STRINGS_DIR = 'localizableStringsDir'


class LocalizableStringsDirOption(SupportsCapabilities):
    @property
    def localizable_strings_dir(self) -> str | None:
        """
        Resource folder name where the main locale strings are stored.
        """
        return self.get_capability(LOCALIZABLE_STRINGS_DIR)

    @localizable_strings_dir.setter
    def localizable_strings_dir(self, value: str) -> None:
        """
        Where to look for localizable strings in the application bundle.
        Defaults to en.lproj.
        """
        self.set_capability(LOCALIZABLE_STRINGS_DIR, value)
