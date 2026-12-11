from appium.options.common.automation_name_option import AUTOMATION_NAME
from appium.options.common.base import PLATFORM_NAME, AppiumOptions
from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['AcmeOptions', 'DeviceSerialOption']

DEVICE_SERIAL = 'deviceSerial'


class DeviceSerialOption(SupportsCapabilities):
    """One capability, one mixin: the pattern all driver options follow."""

    @property
    def device_serial(self) -> str | None:
        """The serial number of the device to automate."""
        return self.get_capability(DEVICE_SERIAL)

    @device_serial.setter
    def device_serial(self, value: str) -> None:
        self.set_capability(DEVICE_SERIAL, value)


class AcmeOptions(AppiumOptions, DeviceSerialOption):
    """Capabilities of the Acme driver."""

    def __init__(self) -> None:
        super().__init__()
        self.set_capability(PLATFORM_NAME, 'Acme')
        self.set_capability(AUTOMATION_NAME, 'Acme')
