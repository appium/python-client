#!/usr/bin/env python

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from appium.webdriver.webdriver import WebDriver

from .extensions.activities import Activities
from .extensions.applications import Applications
from .extensions.clipboard import Clipboard
from .extensions.common import Common
from .extensions.device_time import DeviceTime
from .extensions.display import Display
from .extensions.execute_mobile_command import ExecuteMobileCommand
from .extensions.gsm import Gsm
from .extensions.hw_actions import HardwareActions
from .extensions.keyboard import Keyboard
from .extensions.location import Location
from .extensions.network import Network
from .extensions.performance import Performance
from .extensions.power import Power
from .extensions.remote_fs import RemoteFS
from .extensions.screen_record import ScreenRecord
from .extensions.sms import Sms
from .extensions.system_bars import SystemBars

__all__ = ['UiAutomator2Driver']


# WebDriver goes first: it owns _add_commands(). Its generic copies of these mixins go away in a later PR
class UiAutomator2Driver(
    WebDriver,
    Activities,
    Applications,
    Clipboard,
    Common,
    DeviceTime,
    Display,
    ExecuteMobileCommand,
    Gsm,
    HardwareActions,
    Keyboard,
    Location,
    Network,
    Performance,
    Power,
    RemoteFS,
    ScreenRecord,
    Sms,
    SystemBars,
):
    """WebDriver client for the Appium UiAutomator2 driver (https://github.com/appium/appium-uiautomator2-driver)."""
