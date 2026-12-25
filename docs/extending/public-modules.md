# Public and private modules

This list is the extension API for driver and plugin authors: see [Writing a driver client](driver-client.md) and [Writing a plugin client](plugin-client.md); `examples/acme_driver` is a sample third-party client that is held to it.

The stability rule of the v7 client: a module is public when it is listed here, and then it defines `__all__` with the names that
are part of the API. Everything else under `appium` is private. `test/unit/architecture/test_stability_markers.py` fails when a
core module is missing from this page, when a public module has no `__all__` or when a name in `__all__` does not exist, and the
import-linter contract "Drivers and plugins import only public core modules" keeps driver and plugin modules off the private ones.

Driver modules (`appium.drivers.<name>`) and plugin modules (`appium.plugins.<name>`) are public in full: their `__init__` exports
the driver class, the options class, the locator class and the plugin client; the submodules (`options`, `extensions`, `by`) are
public too and each defines `__all__`. A submodule whose name starts with `_` (such as `extensions._common`) is private;
it defines `__all__` as well, for the same test.

## Public core modules
- `appium.version`
- `appium.common.exceptions`
- `appium.options.common` (`AppiumOptions`)
- `appium.options.common.base`
- `appium.options.common.supports_capabilities`
- `appium.options.common.automation_name_option`
- `appium.options.common.browser_name_option`
- `appium.options.common.event_timings_option`
- `appium.options.common.full_reset_option`
- `appium.options.common.new_command_timeout_option`
- `appium.options.common.no_reset_option`
- `appium.options.common.print_page_source_on_find_failure_option`
- `appium.protocols.webdriver.can_add_commands`
- `appium.protocols.webdriver.can_execute_commands`
- `appium.protocols.webdriver.can_execute_scripts`
- `appium.protocols.webdriver.can_find_elements`
- `appium.webdriver` (`Remote`, `WebElement`)
- `appium.webdriver.webdriver`
- `appium.webdriver.webelement`
- `appium.webdriver.appium_command`
- `appium.webdriver.appium_connection`
- `appium.webdriver.appium_service`
- `appium.webdriver.clash_policy`
- `appium.webdriver.client_config`
- `appium.webdriver.command_method`
- `appium.webdriver.errorhandler`
- `appium.webdriver.switch_to`
- `appium.webdriver.common.appiumby`
- `appium.webdriver.extensions.action_helpers`
- `appium.webdriver.extensions.context`
- `appium.webdriver.extensions.log_event`
- `appium.webdriver.extensions.logs`
- `appium.webdriver.extensions.session`
- `appium.webdriver.extensions.settings`

## Private core modules
- `appium._internal.helper`
- `appium._internal.logger`
- `appium.webdriver.locator_converter`
