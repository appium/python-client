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


from appium.options.common.automation_name_option import AUTOMATION_NAME
from appium.options.common.base import AppiumOptions

from .autodownload_enabled_option import AutodownloadEnabledOption
from .chrome_options_option import ChromeOptionsOption
from .chromedriver_port_option import ChromedriverPortOption
from .disable_build_check_option import DisableBuildCheckOption
from .edge_options_option import EdgeOptionsOption
from .executable_dir_option import ExecutableDirOption
from .executable_option import ExecutableOption
from .log_path_option import LogPathOption
from .use_system_executable_option import UseSystemExecutableOption
from .verbose_option import VerboseOption

__all__ = ['ChromiumOptions']


class ChromiumOptions(
    AppiumOptions,
    AutodownloadEnabledOption,
    ChromeOptionsOption,
    ChromedriverPortOption,
    DisableBuildCheckOption,
    EdgeOptionsOption,
    ExecutableOption,
    ExecutableDirOption,
    LogPathOption,
    UseSystemExecutableOption,
    VerboseOption,
):
    @property
    def default_capabilities(self) -> dict:
        return {
            AUTOMATION_NAME: 'Chromium',
        }
