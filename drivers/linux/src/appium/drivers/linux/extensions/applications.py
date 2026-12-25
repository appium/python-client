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

from typing import Any

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

from ._common import without_none

__all__ = ['Applications']


class Applications(CanExecuteScripts):
    """An app is named by `app_path` (an executable of the server host) or by `process_id`, never both."""

    def launch_app(
        self,
        app_path: str | None = None,
        *,
        process_id: int | None = None,
        arguments: list[str] | None = None,
        environment: dict[str, str] | None = None,
    ) -> list[str]:
        """Starts the app and makes it the application under test; a running app is activated instead.

        Pass exactly one of `app_path` and `process_id`: there is no fallback to the application under test.

        Args:
            app_path: The executable: an absolute path, or a name on the `PATH` of the server
            process_id: A running process (or the parent of one) to attach to
            arguments: Command line arguments; ignored for a running app
            environment: Extra environment variables; ignored for a running app

        Returns:
            The window handles of the app
        """
        args = without_none(appPath=app_path, processId=process_id, arguments=arguments, environment=environment)
        return self.execute_script('linux: launchApp', args)['windows']

    def activate_app(self, app_path: str | None = None, *, process_id: int | None = None) -> list[str]:
        """Brings the app to the front and makes it the application under test, starting `app_path` if needed.

        Without arguments the current application under test is activated.

        Returns:
            The window handles of the app
        """
        args = without_none(appPath=app_path, processId=process_id)
        return self.execute_script('linux: activateApp', args)['windows']

    def terminate_app(self, app_path: str | None = None, *, process_id: int | None = None) -> bool:
        """Terminates the app; the application under test without arguments.

        Returns:
            `True` if the app was running and has been terminated
        """
        args = without_none(appPath=app_path, processId=process_id)
        return self.execute_script('linux: terminateApp', args)['terminated']

    def query_app_state(self, app_path: str | None = None, *, process_id: int | None = None) -> dict[str, Any]:
        """Tells whether the app runs and lists its windows; the application under test without arguments.

        Returns:
            `state` (one of `ApplicationState`) and `windows`, each with `handle`, `name`, `active`, `minimized`
            and, where the compositor tells, `maximized`, `fullscreen` and `displayId`
        """
        args = without_none(appPath=app_path, processId=process_id)
        return self.execute_script('linux: queryAppState', args)

    def list_applications(self) -> list[dict[str, Any]]:
        """Lists the applications on the accessibility bus, each with `name` and `pid`."""
        return self.execute_script('linux: listApplications')
