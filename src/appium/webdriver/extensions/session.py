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


from selenium.common.exceptions import UnknownMethodException

from appium._internal.logger import logger
from appium.protocols.webdriver.can_execute_commands import CanExecuteCommands

from ..appium_command import AppiumCommand as Command

__all__ = ['Session']


class Session(CanExecuteCommands):
    _supports_get_session: bool

    def _get_session_details(self, params: dict | None = None) -> dict | None:
        """Return the legacy Get Session response, or None if the endpoint is unsupported."""
        if not self._supports_get_session:
            return None
        try:
            return self.execute(Command.GET_SESSION, params)
        except UnknownMethodException:
            self._supports_get_session = False
            return None

    @property
    def events(self) -> dict:
        """Retrieves events information from the current session

        Usage:
            events = driver.events

        Returns:
            `dict`:  containing events timing information from the current session
        """
        try:
            response = self._get_session_details()
            if response is not None:
                return response['value']['events']
            return self.execute(Command.GET_EVENTS)['value'] or {}
        except Exception as e:
            logger.warning('Could not find events information in the session. Error: %s', e)
            return {}

    def _add_commands(self) -> None:
        self.command_executor.add_command(Command.GET_SESSION, 'GET', '/session/$sessionId')
