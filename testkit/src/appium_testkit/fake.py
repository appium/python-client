"""Sessions on the Appium fake driver (a device-free server driver) for the functional tests of plugins."""

import base64
import struct
import zlib
from collections.abc import Callable
from pathlib import Path

from appium.options.common import AppiumOptions
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE

FAKE_APP = Path(__file__).parent / 'fixtures' / 'fake_app.xml'


def fake_driver() -> WebDriver:
    """Starts a session on the fake driver; the caller quits it."""
    options = AppiumOptions().load_capabilities(
        {
            'platformName': 'Fake',
            'appium:automationName': 'Fake',
            'appium:deviceName': 'Fake',
            'appium:app': str(FAKE_APP),
        }
    )
    return WebDriver(command_executor=SERVER_URL_BASE, options=options)


def png(width: int, height: int, pixel: Callable[[int, int], int]) -> str:
    """A base64 encoded grayscale PNG; `pixel(x, y)` returns 0..255."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack('>I', len(data)) + body + struct.pack('>I', zlib.crc32(body))

    raw = b''.join(b'\x00' + bytes(pixel(x, y) for x in range(width)) for y in range(height))
    data = (
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 0, 0, 0, 0))
        + chunk(b'IDAT', zlib.compress(raw))
        + chunk(b'IEND', b'')
    )
    return base64.b64encode(data).decode()
