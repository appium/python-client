"""Samples of docs/plugins/storage.md; each section is included into the page."""

from pathlib import Path

from appium.drivers.uiautomator2 import UiAutomator2Driver
from appium.plugins.storage import StorageClient


def manage() -> None:
    # --8<-- [start:manage]
    # no session is needed: the client talks to the server
    with StorageClient('http://127.0.0.1:4723') as storage:
        storage.add(Path('/path/to/app.apk'))  # stored as app.apk
        storage.add('/path/to/other.apk', name='renamed.apk')
        for item in storage.list():
            print(item.name, item.path, item.size)
        storage.delete('renamed.apk')
        storage.reset()  # removes every item
    # --8<-- [end:manage]


def from_driver(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:from-driver]
    # uses the server of a running session, with its authentication and timeouts
    storage = StorageClient.from_driver(driver)
    storage.add('/path/to/app.apk')
    # --8<-- [end:from-driver]
