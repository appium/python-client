from typing import Generic, TypeVar

from appium.protocols.webdriver.can_add_commands import CanAddCommands
from appium.protocols.webdriver.can_execute_commands import CanExecuteCommands
from appium.webdriver.clash_policy import ClashPolicy

__all__ = ['AcmeLogsMixin', 'AcmeLogsPlugin']

ACME_LOGS = 'acmeLogs'
ACME_LOGS_ROUTE = ('GET', '/session/$sessionId/acme/logs')

D = TypeVar('D', bound=CanAddCommands)


class AcmeLogsMixin(CanExecuteCommands):
    """The methods of the plugin, for a custom driver class: `class MyDriver(AcmeDriver, AcmeLogsMixin)`."""

    def acme_logs(self) -> list[str]:
        """The logs the Acme server plugin collected for this session."""
        return self.execute(ACME_LOGS)['value']

    def _add_commands(self) -> None:
        self.command_executor.add_command(ACME_LOGS, *ACME_LOGS_ROUTE)


class AcmeLogsPlugin(AcmeLogsMixin, Generic[D]):
    """Client of a server plugin that works with any driver: `AcmeLogsPlugin(driver).acme_logs()`.

    Nothing is registered globally: the route is added to this driver instance only.
    """

    def __init__(self, driver: D, clash_policy: ClashPolicy = ClashPolicy.FAIL) -> None:
        self.driver = driver
        driver.add_commands({ACME_LOGS: ACME_LOGS_ROUTE}, clash_policy)

    @property
    def command_executor(self):  # type: ignore[override]
        return self.driver.command_executor

    def execute(self, driver_command: str, params: dict | None = None) -> dict:
        return self.driver.execute(driver_command, params)

    def _add_commands(self) -> None:
        """Commands are registered in the constructor."""
