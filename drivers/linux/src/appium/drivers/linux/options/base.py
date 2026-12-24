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
from appium.options.common.base import PLATFORM_NAME, AppiumOptions

from .app_path_option import AppPathOption
from .arguments_option import ArgumentsOption
from .chromedriver_executable_dir_option import ChromedriverExecutableDirOption
from .chromedriver_executable_option import ChromedriverExecutableOption
from .chromedriver_forward_bidi_option import ChromedriverForwardBidiOption
from .click_settle_delay_option import ClickSettleDelayOption
from .environment_option import EnvironmentOption
from .launch_timeout_option import LaunchTimeoutOption
from .process_id_option import ProcessIdOption
from .search_all_windows_option import SearchAllWindowsOption
from .skip_app_kill_option import SkipAppKillOption
from .webview_devtools_port_option import WebviewDevtoolsPortOption
from .webview_enabled_option import WebviewEnabledOption

__all__ = ['LinuxOptions']


class LinuxOptions(
    AppiumOptions,
    AppPathOption,
    ArgumentsOption,
    EnvironmentOption,
    ProcessIdOption,
    LaunchTimeoutOption,
    ClickSettleDelayOption,
    SearchAllWindowsOption,
    SkipAppKillOption,
    WebviewEnabledOption,
    WebviewDevtoolsPortOption,
    ChromedriverExecutableOption,
    ChromedriverExecutableDirOption,
    ChromedriverForwardBidiOption,
):
    """Capabilities of the Appium Linux driver."""

    @property
    def default_capabilities(self) -> dict:
        return {
            AUTOMATION_NAME: 'Linux',
            PLATFORM_NAME: 'linux',
        }
