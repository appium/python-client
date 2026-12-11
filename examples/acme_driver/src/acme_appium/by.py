from appium.webdriver.common.appiumby import AppiumBy, ByType

__all__ = ['AcmeBy']


class AcmeBy(AppiumBy):
    """Locator strategies of the Acme driver. Extending `AppiumBy` keeps the cross-platform ones available."""

    ACME_LABEL: ByType = '-acme label'
