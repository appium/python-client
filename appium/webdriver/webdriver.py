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

import copy
import threading
import weakref
from collections.abc import Callable, Generator
from ipaddress import AddressValueError, IPv6Address
from typing import TYPE_CHECKING, Any

from selenium.common.exceptions import (
    InvalidArgumentException,
    SessionNotCreatedException,
    WebDriverException,
)
from selenium.webdriver.remote.command import Command as RemoteCommand
from selenium.webdriver.remote.remote_connection import RemoteConnection

# `selenium.webdriver.Remote` could be used instead, but Pyright wouldn't locate the class properly.
from selenium.webdriver.remote.webdriver import WebDriver as Remote
from typing_extensions import Self

from appium.common.logger import logger
from appium.options.common.base import APPIUM_PREFIX, AppiumOptions

from .appium_connection import AppiumConnection
from .client_config import AppiumClientConfig
from .errorhandler import MobileErrorHandler
from .extensions.action_helpers import ActionHelpers
from .extensions.android.activities import Activities
from .extensions.android.common import Common
from .extensions.android.display import Display
from .extensions.android.gsm import Gsm
from .extensions.android.network import Network
from .extensions.android.performance import Performance
from .extensions.android.power import Power
from .extensions.android.sms import Sms
from .extensions.android.system_bars import SystemBars
from .extensions.applications import Applications
from .extensions.clipboard import Clipboard
from .extensions.context import Context
from .extensions.device_time import DeviceTime
from .extensions.execute_driver import ExecuteDriver
from .extensions.execute_mobile_command import ExecuteMobileCommand
from .extensions.hw_actions import HardwareActions
from .extensions.images_comparison import ImagesComparison
from .extensions.keyboard import Keyboard
from .extensions.location import Location
from .extensions.log_event import LogEvent
from .extensions.logs import Logs
from .extensions.remote_fs import RemoteFS
from .extensions.screen_record import ScreenRecord
from .extensions.session import Session
from .extensions.settings import Settings
from .locator_converter import AppiumLocatorConverter
from .mobilecommand import MobileCommand as Command
from .switch_to import MobileSwitchTo
from .webelement import WebElement as MobileWebElement

if TYPE_CHECKING:
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.relative_locator import RelativeBy


class ExtensionBase:
    """
    Used to define an extension command as driver's methods.

    Example:
        When you want to add `example_command` which calls a get request to
        `/session/$sessionId/path/to/your/custom/url`.

        #. Defines an extension as a subclass of `ExtensionBase`
            .. code-block:: python

                class YourCustomCommand(ExtensionBase):
                    def method_name(self):
                        return 'custom_method_name'

                    # Define a method with the name of `method_name`
                    def custom_method_name(self):
                        # Generally the response of Appium follows `{ 'value': { data } }`
                        # format.
                        return self.execute()['value']

                    # Used to register the command pair as "Appium command" in this driver.
                    def add_command(self):
                        return ('GET', '/session/$sessionId/path/to/your/custom/url')

        #. Creates a session with the extension.
            .. code-block:: python

                # Appium capabilities
                options = AppiumOptions()
                driver = webdriver.Remote('http://localhost:4723/wd/hub', options=options,
                    extensions=[YourCustomCommand])

        #. Calls the custom command
            .. code-block:: python

                # Then, the driver calls a get request against
                # `/session/$sessionId/path/to/your/custom/url`. `$sessionId` will be
                # replaced properly in the driver. Then, the method returns
                # the `value` part of the response.
                driver.custom_method_name()

        #. Remove added commands (if needed)
            .. code-block:: python

                # New commands are added to this driver only. This removes them
                # from it. A command named after a property of the driver, such as
                # 'orientation', replaces it on the class for every driver, until
                # each driver that added it has deleted it.
                driver.delete_extensions()


        You can give arbitrary arguments for the command like the below.

        .. code-block:: python

            class YourCustomCommand(ExtensionBase):
                def method_name(self):
                    return 'custom_method_name'

                def custom_method_name(self, argument):
                    return self.execute(argument)['value']

                def add_command(self):
                    return ('post', '/session/$sessionId/path/to/your/custom/url')

            driver = webdriver.Remote('http://localhost:4723/wd/hub', options=options,
                extensions=[YourCustomCommand])

            # Then, the driver sends a post request to `/session/$sessionId/path/to/your/custom/url`
            # with `{'dummy_arg': 'as a value'}` JSON body.
            driver.custom_method_name({'dummy_arg': 'as a value'})


        When you customize the URL dynamically with element id.

        .. code-block:: python

            class CustomURLCommand(ExtensionBase):
                def method_name(self):
                    return 'custom_method_name'

                def custom_method_name(self, element_id):
                    return self.execute({'id': element_id})['value']

                def add_command(self):
                    return ('GET', '/session/$sessionId/path/to/your/custom/$id/url')

            driver = webdriver.Remote('http://localhost:4723/wd/hub', options=options,
                extensions=[CustomURLCommand])
            element = driver.find_element(by=AppiumBy.ACCESSIBILITY_ID, value='id')

            # Then, the driver calls a get request to `/session/$sessionId/path/to/your/custom/$id/url`
            # with replacing the `$id` with the given `element.id`
            driver.custom_method_name(element.id)

    """

    def __init__(self, execute: Callable[[str, dict], dict[str, Any]]):
        self._execute = execute

    def execute(self, parameters: dict[str, Any] | None = None) -> Any:
        param = {}
        if parameters:
            param = parameters
        return self._execute(self.method_name(), param)

    def method_name(self) -> str:
        """
        Expected to return a method name.
        This name will be available as a driver method.

        Returns:
            'str' The method name.
        """
        raise NotImplementedError()

    def add_command(self) -> tuple[str, str]:
        """
        Expected to define the pair of HTTP method and its URL.

        The pair is registered under the method name in a table that every driver of the
        process shares, and delete_extensions() leaves it there. So when extensions use the
        same method name with a different HTTP method or URL, every driver sends that command
        with the pair registered last.
        """
        raise NotImplementedError()


def _get_remote_connection_and_client_config(
    command_executor: str | AppiumConnection, client_config: AppiumClientConfig | None = None
) -> tuple[AppiumConnection, AppiumClientConfig | None]:
    """Return the pair of command executor and client config.
    If the given command executor is a custom one, returned client config will
    be None since the custom command executor has its own client config already.
    The custom command executor's one will be prior than the given client config.
    """
    if not isinstance(command_executor, str):
        # client config already defined in the custom command executor
        # will be prior than the given one.
        return (command_executor, None)

    # command_executor is str

    # Do not keep None to avoid warnings in Selenium
    # which can prevent with ClientConfig instance usage.
    new_client_config = AppiumClientConfig(remote_server_addr=command_executor) if client_config is None else client_config
    return (AppiumConnection(client_config=new_client_config), new_client_config)


def _format_url_host(host: Any) -> str:
    """Wraps an IPv6 address in brackets, as a URL requires, and leaves other hosts as they are."""
    host = str(host)
    try:
        IPv6Address(host)
    except AddressValueError:
        return host
    return f'[{host}]'


def _get_direct_connect_value(caps: dict[str, Any], key: str) -> Any:
    for candidate in (f'{APPIUM_PREFIX}{key}', key):
        value = caps.get(candidate)
        if value is not None and (value != '' or key == 'directConnectPath'):
            return value
    return None


class _PropertyExtension:
    """Extensions named after a property of a driver class, which only that class can replace"""

    def __init__(self, replaced: Any) -> None:
        # What the driver class itself had under that name, if anything
        self.replaced = replaced
        # The drivers of that class that added one, in order. The method of the last one is on the
        # class. They are weak references, so that a driver dropped without quit() is not kept
        # alive, unless its method is the one on the class.
        self.drivers: list[weakref.ref[WebDriver]] = []


class _PropertyExtensions:
    """The extensions named after a property of a driver class. An extension replaces the property
    on the class while a driver that added it has not deleted it, and the last driver to delete it
    gives the property back."""

    def __init__(self) -> None:
        # By the driver class and the name of the property
        self._extensions: dict[tuple[type, str], _PropertyExtension] = {}
        # Guards the extensions, the driver class attributes that they replace and the
        # _class_extensions of the drivers
        self._lock = threading.RLock()

    def is_property(self, driver_class: type, name: str) -> bool:
        """Whether the name is a property of the driver class, also while an extension replaces it
        on that class or on a base class"""
        with self._lock:
            for klass in driver_class.__mro__:
                if name in vars(klass):
                    return (klass, name) in self._extensions or isinstance(vars(klass)[name], property)
            return False

    def add(self, driver: 'WebDriver', name: str, instance: 'ExtensionBase') -> bool:
        """Put the method of the extension on the class of the driver, if the name is a property of
        that class. The check and the change take one hold of the lock.

        Returns:
            Whether the name is a property, so that the method is on the class.
        """
        driver_class = type(driver)
        with self._lock:
            if not self.is_property(driver_class, name):
                return False
            extension = self._extensions.get((driver_class, name))
            if extension is None:
                extension = self._extensions[(driver_class, name)] = _PropertyExtension(vars(driver_class).get(name))
            # A later extension of this driver with the same name replaces the earlier one
            extension.drivers = [driver_ref for driver_ref in extension.drivers if driver_ref() is not driver]
            extension.drivers.append(weakref.ref(driver))
            driver._class_extensions[name] = instance
            setattr(driver_class, name, getattr(instance, name))
            return True

    def delete(self, driver: 'WebDriver', name: str) -> None:
        """Delete the extension that the driver added under the name"""
        driver_class = type(driver)
        with self._lock:
            # Under the lock, as another driver that deletes its own reads the extension of this one
            del driver._class_extensions[name]
            extension = self._extensions[(driver_class, name)]
            # The other drivers that still exist, held strongly while the method is set
            others = [
                other
                for other in (driver_ref() for driver_ref in extension.drivers)
                if other is not None and other is not driver
            ]
            extension.drivers = [weakref.ref(other) for other in others]
            if others:
                # Another driver still has one, so the method of its own extension goes back
                # on the class, with the state that extension has
                setattr(driver_class, name, getattr(others[-1]._class_extensions[name], name))
                return
            del self._extensions[(driver_class, name)]
            if extension.replaced is None:
                # The property is inherited, as 'contexts' is
                delattr(driver_class, name)
            else:
                # The property is defined on the class itself, as 'orientation' is on WebDriver
                setattr(driver_class, name, extension.replaced)


_property_extensions = _PropertyExtensions()


class WebDriver(
    Remote,
    ActionHelpers,
    Activities,
    Applications,
    Clipboard,
    Context,
    Common,
    DeviceTime,
    Display,
    ExecuteDriver,
    ExecuteMobileCommand,
    Gsm,
    HardwareActions,
    ImagesComparison,
    Keyboard,
    Location,
    LogEvent,
    Logs,
    Network,
    Performance,
    Power,
    RemoteFS,
    ScreenRecord,
    Session,
    Settings,
    Sms,
    SystemBars,
):
    def __init__(
        self,
        command_executor: str | AppiumConnection = 'http://127.0.0.1:4723',
        extensions: list[type['ExtensionBase']] | None = None,
        options: AppiumOptions | list[AppiumOptions] | None = None,
        client_config: AppiumClientConfig | None = None,
        *,
        _existing_session: tuple[str, dict[str, Any]] | None = None,
    ):
        if isinstance(options, list):
            # Normalize before Selenium separates common and alternative capabilities.
            options = [
                AppiumOptions().load_capabilities(AppiumOptions.as_w3c(option.to_capabilities())['capabilities']['alwaysMatch'])
                for option in options
            ]
        command_executor, client_config = _get_remote_connection_and_client_config(
            command_executor=command_executor, client_config=client_config
        )
        self._existing_session = _existing_session
        super().__init__(
            command_executor=command_executor,
            options=options,  # type: ignore[arg-type]
            locator_converter=AppiumLocatorConverter(),
            web_element_cls=MobileWebElement,
            client_config=client_config,
        )

        # to explicitly set type after the initialization
        self.command_executor: RemoteConnection

        self._add_commands()

        self.error_handler = MobileErrorHandler()

        effective_client_config = self.command_executor.client_config
        if (
            isinstance(effective_client_config, AppiumClientConfig)
            and effective_client_config.direct_connection
            and (_existing_session is None or self.caps)
        ):
            self._update_command_executor(keep_alive=effective_client_config.keep_alive)

        self._absent_extensions: set[str] = set()

        self._extensions = extensions or []
        # Extensions named after a property, which only the class can replace, by name. The driver
        # keeps its instances, so that one goes back on the class with its state when another
        # driver deletes its own
        self._class_extensions: dict[str, ExtensionBase] = {}
        # Extensions added to this driver only
        self._instance_extension_names: set[str] = set()
        for extension in self._extensions:
            self._add_extension(extension)

    @classmethod
    def attach_to(
        cls,
        session_id: str,
        command_executor: str | AppiumConnection = 'http://127.0.0.1:4723',
        *,
        capabilities: dict[str, Any] | None = None,
        client_config: AppiumClientConfig | None = None,
        extensions: list[type['ExtensionBase']] | None = None,
    ) -> Self:
        """Attach to a running session at the given Appium endpoint.

        Pass the capabilities returned when the session was created if needed.
        By default, driver.capabilities is empty. The first command checks whether
        the session is still active. Calling quit() ends the shared session.
        """
        if not isinstance(session_id, str) or not session_id.strip():
            raise InvalidArgumentException('session_id must be a non-empty string')
        return cls(
            command_executor=command_executor,
            options=AppiumOptions(),
            client_config=client_config,
            extensions=extensions,
            _existing_session=(session_id, copy.deepcopy(capabilities or {})),
        )

    if TYPE_CHECKING:

        def find_element(self, by: str | By | RelativeBy = By.ID, value: str | dict | None = None) -> 'MobileWebElement': ...

        def find_elements(  # type: ignore[override]
            self, by: str | By | RelativeBy = By.ID, value: str | dict | None = None
        ) -> list['MobileWebElement']: ...

    def delete_extensions(self) -> None:
        """Delete the extension methods added to this driver. An extension named after a property
        of the driver stays on the class while another driver that added it has not deleted it,
        and the last one to delete it gives the property back."""
        for name in list(self._instance_extension_names):
            self._instance_extension_names.discard(name)
            delattr(self, name)
        self._delete_property_extensions()

    def quit(self) -> None:
        """Quits the driver and closes every associated window. The extensions named after a
        property of the driver that this driver added are deleted, so the class keeps no reference
        to this driver."""
        try:
            super().quit()
        finally:
            self._delete_property_extensions()

    def _add_extension(self, extension: type['ExtensionBase']) -> None:
        instance = extension(self.execute)
        method_name = instance.method_name()
        if hasattr(type(self), method_name):
            logger.debug(f"Overriding the method '{method_name}'")

        # An instance attribute cannot shadow a property, so a property is replaced on the class
        # of this driver, which may define the property itself. That replaces it for every driver
        # of the class, until each driver that added it calls delete_extensions() or quit().
        if not _property_extensions.add(self, method_name, instance):
            if method_name in vars(self) and method_name not in self._instance_extension_names:
                # Such as 'session_id': the attribute of this driver stays as it is, as it did
                # when the method went on the class
                logger.warning(
                    f"The driver already has an attribute named '{method_name}', so the extension method is not added"
                )
            else:
                # Add the method to this driver only: on the class, it would call the session
                # of the driver created last, from every driver. An earlier extension of this
                # driver with the same name is replaced, as its command is below: the last one wins.
                setattr(self, method_name, getattr(instance, method_name))
                self._instance_extension_names.add(method_name)
        method, url_cmd = instance.add_command()
        self.command_executor.add_command(method_name, method.upper(), url_cmd)

    def _delete_property_extensions(self) -> None:
        # The dict is missing when quit() runs before __init__ has added the extensions
        for name in list(getattr(self, '_class_extensions', {})):
            _property_extensions.delete(self, name)

    def _update_command_executor(self, keep_alive: bool) -> None:
        """Update command executor following directConnect feature"""
        direct_protocol = 'directConnectProtocol'
        direct_host = 'directConnectHost'
        direct_port = 'directConnectPort'
        direct_path = 'directConnectPath'

        if not self.caps:
            raise ValueError('Driver capabilities must be defined')
        keys = (direct_protocol, direct_host, direct_port, direct_path)
        values = {key: _get_direct_connect_value(self.caps, key) for key in keys}
        if any(val is None for val in values.values()):
            details = ' '.join(f"{key}: '{values[key] if values[key] is not None else ''}'" for key in keys)
            logger.debug(f'Direct connect capabilities from server were:\n{details} ')
            return

        protocol = values[direct_protocol]
        hostname = _format_url_host(values[direct_host])
        port = values[direct_port]
        path = values[direct_path]
        executor = f'{protocol}://{hostname}:{port}{path}'

        logger.debug('Updated request endpoint to %s', executor)

        # Keep the existing executor, including custom constructor arguments and state.
        # The client configuration given by a user, e.g. the read timeout, the proxy or
        # the authentication credentials, must be kept as-is. Only the endpoint the client
        # talks to changes, thus a copy of the current configuration is reused instead of
        # building a brand-new one out of the endpoint URL.
        client_config = copy.copy(self.command_executor.client_config)
        client_config.remote_server_addr = executor
        client_config.keep_alive = keep_alive
        if hasattr(self.command_executor, '_conn'):
            self.command_executor._conn.clear()
        self.command_executor._client_config = client_config
        # Proxy selection (including no_proxy) can change with the endpoint.
        self.command_executor._proxy_url = client_config.get_proxy_url()
        if keep_alive:
            self.command_executor._conn = self.command_executor._get_connection_manager()

    # https://github.com/SeleniumHQ/selenium/blob/06fdf2966df6bca47c0ae45e8201cd30db9b9a49/py/selenium/webdriver/remote/webdriver.py#L277
    # noinspection PyAttributeOutsideInit
    def start_session(self, capabilities: dict | AppiumOptions, browser_profile: str | None = None) -> None:
        """Creates a new session with the desired capabilities.

        Override for Appium

        Args:
            capabilities: Read https://github.com/appium/appium/blob/master/docs/en/writing-running-appium/caps.md
             for more details.
            browser_profile: Browser profile
        """
        self._supports_get_session = True
        if self._existing_session is not None:
            self.session_id, self.caps = self._existing_session
            self._existing_session = None
            return

        if not isinstance(capabilities, (dict, AppiumOptions)):
            raise InvalidArgumentException('Capabilities must be a dictionary or AppiumOptions instance')

        if isinstance(capabilities, AppiumOptions):
            w3c_caps = capabilities.to_w3c()
        elif (
            set(capabilities) == {'capabilities'}
            and isinstance(capabilities['capabilities'], dict)
            and {'alwaysMatch', 'firstMatch'}.issubset(capabilities['capabilities'])
        ):
            # Selenium already creates the W3C envelope when given a list of options.
            w3c_caps = copy.deepcopy(capabilities)
        else:
            w3c_caps = AppiumOptions.as_w3c(capabilities)
        response = self.execute(RemoteCommand.NEW_SESSION, w3c_caps)
        # https://w3c.github.io/webdriver/#new-session
        if not isinstance(response, dict):
            raise SessionNotCreatedException(
                f'A valid W3C session creation response must be a dictionary. Got "{response}" instead'
            )
        # Due to a W3C spec parsing misconception some servers
        # pack the createSession response stuff into 'value' dictionary and
        # some other put it to the top level of the response JSON nesting hierarchy
        get_response_value: Callable[[str], Any | None] = lambda key: (
            response.get(key) or (response['value'].get(key) if isinstance(response.get('value'), dict) else None)
        )
        session_id = get_response_value('sessionId')
        if not session_id:
            raise SessionNotCreatedException(
                f'A valid W3C session creation response must contain a non-empty "sessionId" entry. Got "{response}" instead'
            )
        self.session_id = session_id
        self.caps = get_response_value('capabilities') or {}

    def execute(self, driver_command: str | Generator[dict[str, Any], Any, Any], params: dict[str, Any] | None = None) -> Any:
        if driver_command == Command.GET_CAPABILITIES:
            return self._get_session_capabilities(params)
        return super().execute(driver_command, params)

    def _get_session_capabilities(self, params: dict[str, Any] | None) -> dict:
        response = self._get_session_details(params)
        if response is not None:
            return response

        response = super().execute(Command.GET_APPIUM_SESSION_CAPABILITIES, params)
        value = response.get('value') if isinstance(response, dict) else None
        if not isinstance(value, dict) or not isinstance(value.get('capabilities'), dict):
            raise WebDriverException('Expected a capabilities dictionary in the Appium session capabilities response')
        return {**response, 'value': value['capabilities']}

    def get_status(self) -> dict:
        """
        Get the Appium server status

        Usage:
            driver.get_status()

        Returns:
            dict: The status information

        """
        return self.execute(Command.GET_STATUS)['value']

    def create_web_element(self, element_id: int | str) -> MobileWebElement:
        """Creates a web element with the specified element_id.

        Overrides method in Selenium WebDriver in order to always give them
        Appium WebElement

        Args:
            element_id: The element id to create a web element

        Returns:
            `MobileWebElement`
        """
        return MobileWebElement(self, element_id)

    @property
    def switch_to(self) -> MobileSwitchTo:
        """Returns an object containing all options to switch focus into

        Override for appium

        Returns:
            `appium.webdriver.switch_to.MobileSwitchTo`

        """

        return MobileSwitchTo(self)

    # MJSONWP for Selenium v4
    @property  # type: ignore[override]
    def orientation(self) -> str:
        """
        Gets the current orientation of the device

        Example:

            .. code-block:: python

                orientation = driver.orientation
        """
        return self.execute(Command.GET_SCREEN_ORIENTATION)['value']

    # MJSONWP for Selenium v4
    @orientation.setter
    def orientation(self, value: str) -> None:
        """
        Sets the current orientation of the device

        Args:
         - value: orientation to set it to.

        Example:
            .. code-block:: python

                driver.orientation = 'landscape'
        """
        allowed_values = ['LANDSCAPE', 'PORTRAIT']
        v = value.upper()
        if v in allowed_values:
            self.execute(Command.SET_SCREEN_ORIENTATION, {'orientation': v})
        else:
            raise WebDriverException("You can only set the orientation to 'LANDSCAPE' and 'PORTRAIT'")

    def _add_commands(self) -> None:
        # call the overridden command binders from all mixin classes except for
        # appium.webdriver.webdriver.WebDriver and its sub-classes
        # https://github.com/appium/python-client/issues/342
        for mixin_class in filter(lambda x: not issubclass(x, WebDriver), self.__class__.__mro__):
            if hasattr(mixin_class, self._add_commands.__name__):
                get_atter = getattr(mixin_class, self._add_commands.__name__, None)
                if get_atter:
                    get_atter(self)

        self.command_executor.add_command(Command.GET_STATUS, 'GET', '/status')
        MobileWebElement.add_commands(self.command_executor)
        self.command_executor.add_command(
            Command.GET_APPIUM_SESSION_CAPABILITIES, 'GET', '/session/$sessionId/appium/capabilities'
        )
        self.command_executor.add_command(Command.GET_CAPABILITIES, 'GET', '/session/$sessionId')

        self.command_executor.add_command(Command.GET_SCREEN_ORIENTATION, 'GET', '/session/$sessionId/orientation')
        self.command_executor.add_command(Command.SET_SCREEN_ORIENTATION, 'POST', '/session/$sessionId/orientation')
