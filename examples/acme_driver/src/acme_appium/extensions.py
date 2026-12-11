from typing import Any

from appium.protocols.webdriver.can_execute_commands import CanExecuteCommands
from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

__all__ = ['Battery', 'Beep']

BATTERY_LEVEL = 'acmeBatteryLevel'


class Beep(CanExecuteScripts):
    """A `mobile:` command of the driver, wrapped as a method: no route of its own is needed."""

    def beep(self, times: int = 1) -> Any:
        """Make the device beep `times` times."""
        return self.execute_script('mobile: beep', {'times': times})


class Battery(CanExecuteCommands):
    """A command with a route of its own, registered when the driver is created."""

    def battery_level(self) -> int:
        """The battery level of the device in percent."""
        return self.execute(BATTERY_LEVEL)['value']

    def _add_commands(self) -> None:
        # Called by WebDriver for every mixin of the driver class
        self.command_executor.add_command(BATTERY_LEVEL, 'GET', '/session/$sessionId/acme/battery')
