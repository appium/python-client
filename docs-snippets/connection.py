"""Samples of docs/concepts/connection.md; each section is included into the page."""

import urllib3

from appium import webdriver
from appium.drivers.xcuitest import XCUITestOptions
from appium.options.common import AppiumOptions
from appium.webdriver.appium_connection import AppiumConnection
from appium.webdriver.client_config import AppiumClientConfig


def direct_connect() -> None:
    # --8<-- [start:direct-connect]
    # load_capabilities API could be used to
    # load options mapping stored in a dictionary
    options = XCUITestOptions().load_capabilities(
        {
            'platformVersion': '13.4',
            'deviceName': 'iPhone Simulator',
            'app': '/full/path/to/app/UICatalog.app.zip',
        }
    )

    client_config = AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723', direct_connection=True)

    driver = webdriver.Remote(
        'http://127.0.0.1:4723',
        options=options,
        client_config=client_config,
    )
    # --8<-- [end:direct-connect]
    driver.quit()


def relax_ssl() -> None:
    # --8<-- [start:ssl]
    options = AppiumOptions()
    options.platform_name = 'mac'
    options.automation_name = 'safari'
    # set_capability API allows to provide any custom option
    # calls to it could be chained
    options.set_capability('browser_name', 'safari')

    client_config = AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723', ignore_certificates=True)
    driver = webdriver.Remote(options=options, client_config=client_config)
    # --8<-- [end:ssl]
    driver.quit()


def pool_manager_arguments() -> None:
    # --8<-- [start:pool-manager]
    # Retry connection error up to 3 times.
    # Selenium passes the arguments under the nested 'init_args_for_pool_manager' key to urllib3.PoolManager.
    init_args_for_pool_manager = {
        'init_args_for_pool_manager': {'retries': urllib3.util.retry.Retry(total=3, connect=3, read=False)}
    }
    client_config = AppiumClientConfig(
        remote_server_addr='http://127.0.0.1:4723', init_args_for_pool_manager=init_args_for_pool_manager
    )
    appium_executor = AppiumConnection(client_config=client_config)

    options = XCUITestOptions()
    options.platform_version = '13.4'
    options.udid = '123456789ABC'
    options.app = '/full/path/to/app/UICatalog.app.zip'
    driver = webdriver.Remote(appium_executor, options=options)
    # --8<-- [end:pool-manager]
    driver.quit()


# --8<-- [start:custom-connection]
class CustomAppiumConnection(AppiumConnection):
    # Can add your own methods for the custom class
    pass


# --8<-- [end:custom-connection]


def custom_connection() -> None:
    # --8<-- [start:custom-connection-use]
    custom_executor = CustomAppiumConnection(remote_server_addr='http://127.0.0.1:4723')

    options = XCUITestOptions().load_capabilities(
        {
            'platformVersion': '13.4',
            'deviceName': 'iPhone Simulator',
            'app': '/full/path/to/app/UICatalog.app.zip',
        }
    )
    driver = webdriver.Remote(custom_executor, options=options)
    # --8<-- [end:custom-connection-use]
    driver.quit()
