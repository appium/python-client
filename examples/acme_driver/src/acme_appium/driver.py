from appium.webdriver.webdriver import WebDriver

from .extensions import Battery, Beep

__all__ = ['AcmeDriver']


class AcmeDriver(WebDriver, Beep, Battery):
    """WebDriver client for the Acme driver.

    `WebDriver` must come first: it registers the commands of every mixin that follows it.
    """
