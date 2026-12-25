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

from .extensions.applications import Applications
from .extensions.clipboard import Clipboard
from .extensions.displays import Displays
from .extensions.media_stream import MediaStream
from .extensions.scrolling import Scrolling
from .extensions.webviews import Webviews

__all__ = ['LinuxDriver']


class LinuxDriver(
    WebDriver,
    Applications,
    Clipboard,
    Displays,
    MediaStream,
    Scrolling,
    Webviews,
):
    """WebDriver client for the Appium Linux driver (https://github.com/appium/appium-linux-driver)."""
