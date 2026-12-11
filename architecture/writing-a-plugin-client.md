# Writing a plugin client

An Appium server plugin adds routes and behavior that work with any driver (images, execute-driver, storage). A plugin client wraps
those routes the same way a driver client wraps driver commands, and it uses the same public extension API. Read
[writing-a-driver-client.md](writing-a-driver-client.md) for the rules (own package name, public modules only, `ClashPolicy`);
`examples/acme_driver/src/acme_appium/logs_plugin.py` is the working reference and the plugin modules of this repository
(`plugins/images`, `plugins/execute_driver`, `plugins/storage`) follow the same shape.

## Two ways to use a plugin, one implementation
- **Composition**: `AcmeLogsPlugin(driver)`. The constructor registers the plugin routes on that driver instance with
  `driver.add_commands({...}, clash_policy)` and the plugin object offers the methods. This works with any driver, nothing is global, and
  two drivers never share a registration.
- **Mixin**: `class MyDriver(AcmeDriver, AcmeLogsMixin)`. The mixin holds the methods and its `_add_commands` registers the routes when
  the driver is created (the same mechanism as for driver mixins).

The plugin class inherits the mixin and forwards `command_executor` and `execute` to the wrapped driver, so the methods are written once.
Type the driver as `CanAddCommands` (`appium.protocols.webdriver.can_add_commands`): any driver with `add_commands` qualifies, including
yours.

## Pieces
1. **Routes**: constants for the command name and the `(method, url template)` pair.
2. **Mixin**: methods over `CanExecuteCommands` (`self.execute(NAME, params)['value']`), and `_add_commands`.
3. **Plugin**: `Plugin(driver, clash_policy=ClashPolicy.FAIL)`. Registering the same definition twice is always a no-op; a different
   definition under a taken name raises `ValueError` unless the policy is `KEEP_EXISTING` or `REPLACE`.
4. **Locators and settings** of the plugin (like `ImagesBy` and `ImagesSetting`) are plain constants next to it.
5. **Extra dependencies** (like `websocket-client` for the storage plugin) belong to the plugin's own distribution, not to the core.

## Testing
Use the driver-agnostic session of the testkit (`generic_w3c_driver()` or `mock_session(WebDriver, ...)`): a plugin client needs only
the core, so its tests need no driver module. Assert the wire request (`assert_last_wire`), that the routes are registered on the wrapped
driver only, and each clash policy; the sample's `contract_test.py` has all three.

Functional tests need a real server with the plugin installed and stay small: one round trip per plugin.
