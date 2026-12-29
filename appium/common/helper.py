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

import base64
from typing import Any

from appium import version as appium_version


def extract_const_attributes(cls: type) -> dict[str, Any]:
    """Return dict with constants attributes and values in the class(e.g. {'VAL1': 1, 'VAL2': 2})

    Args:
        cls: Class to be extracted constants

    Returns:
        dict with constants attributes and values in the class
    """
    return {attr: value for attr, value in vars(cls).items() if not callable(getattr(cls, attr)) and attr.isupper()}


def library_version() -> str:
    """Return a version of this python library"""

    return appium_version.version


def strip_trailing_slash(server_addr: str) -> str:
    """Return the server address without trailing slashes.

    Selenium appends each command path, such as '/session', straight to the server address.
    A trailing slash would turn that into '//session', and Appium server answers it with 404.
    """
    return server_addr.rstrip('/')


def encode_file_to_base64(file_path: str) -> str:
    """Return base64 encoded string for given file"""
    with open(file_path, 'rb') as file:
        return base64.b64encode(file.read()).decode('utf-8')
