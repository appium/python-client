"""Samples of docs/guides/events-and-logs.md; each section is included into the page."""

from appium.drivers.uiautomator2 import UiAutomator2Driver


def events(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:events]
    driver.log_event('appium', 'login-started')  # a custom event: the vendor and the name
    # ... the steps of the test ...
    timings = driver.get_events(['appium:login-started'])  # the events of this type only
    print(timings['appium:login-started'])  # a list of timestamps in milliseconds

    everything = driver.events  # the commands (name, start and end time) and every event
    print([command['cmd'] for command in everything['commands']])
    # --8<-- [end:events]


def logs(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:logs]
    print(driver.log_types)  # what this session supports, for example ['logcat', 'server']
    for entry in driver.get_log('logcat'):
        print(entry['timestamp'], entry['level'], entry['message'])
    # --8<-- [end:logs]
