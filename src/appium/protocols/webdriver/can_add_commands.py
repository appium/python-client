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

from collections.abc import Mapping
from typing import Protocol

from appium.protocols.webdriver.can_execute_commands import CanExecuteCommands
from appium.webdriver.clash_policy import ClashPolicy

__all__ = ['CanAddCommands']


class CanAddCommands(CanExecuteCommands, Protocol):
    """A driver that accepts extra command definitions (see `WebDriver.add_commands`)."""

    def add_commands(
        self,
        commands: Mapping[str, tuple[str, str]],
        policy: ClashPolicy = ClashPolicy.FAIL,
    ) -> None: ...
