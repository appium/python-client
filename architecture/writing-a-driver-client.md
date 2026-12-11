# Writing a driver client

A driver client is a Python package that gives one Appium server driver (yours, or one that has no module in this repository) typed
options, locators and command methods on top of the core `Appium-Python-Client`. The package `examples/acme_driver` (`acme_appium`) is
the working reference: every snippet below is a file there, and its tests (`examples/acme_driver/tests/contract_test.py`) are the
contract test of the extension API.

## Rules
- **Own package name.** Use your own top-level package or namespace (`acme_appium`, `acme_appium.flutter`). `appium.drivers.*` and
  `appium.plugins.*` are reserved for the modules built from this repository: two distributions that write the same file path silently
  overwrite each other on install. Nothing is registered globally; everything hangs off the driver instance.
- **Public API only.** Import from the modules listed in [public-modules.md](public-modules.md) (each has an `__all__`). The private ones
  (`appium._internal.*`, `appium.webdriver.locator_converter`) change without notice. The sample is under an import-linter contract that
  fails when it imports anything else; copy that contract into your project.
- **Depend on the core by range**, e.g. `appium-python-client>=7,<8`, and version your package on its own.
- **Do not duplicate the core.** Anything every driver supports (sessions, contexts, settings, logs, action helpers) is in `WebDriver`.

## Pieces of a driver client
1. **Options** (`options.py`): subclass `AppiumOptions`. One mixin per capability (`SupportsCapabilities` with a property and a setter that
   call `get_capability` / `set_capability`), and set `platformName` and `automationName` in the constructor. The vendor constants
   (`PLATFORM_NAME`, `AUTOMATION_NAME` values) live in your module, not in the core.
2. **Locators** (`by.py`): a class that extends `AppiumBy` and adds your strategies as `ByType` (plain `str`) constants. The cross-platform
   ones stay available. For a one-off strategy, `AppiumBy.of('-my strategy')` is enough.
3. **Commands** (`extensions.py`), three ways, from the simplest:
   - a **`mobile:` command**: a method that calls `self.execute_script('mobile: name', {...})` (mixin over `CanExecuteScripts`);
   - a command with **its own route**: a mixin over `CanExecuteCommands` with `_add_commands`, which `WebDriver` calls for every mixin of
     the driver class and which registers `self.command_executor.add_command(NAME, 'GET', '/session/$sessionId/...')`;
   - **at runtime**, for one driver instance: `driver.add_commands({'name': ('POST', '/session/$sessionId/path')})`, or
     `extensions=[...]` on the constructor with `ExtensionBase` subclasses.
   `ClashPolicy` (`FAIL` by default, `KEEP_EXISTING`, `REPLACE`) decides what happens when a command or method name is taken.
4. **Settings**: a plain class of string constants (like `ImagesSetting`) used with `driver.update_settings({...})`.
5. **The driver class** (`driver.py`): `class AcmeDriver(WebDriver, Beep, Battery)`. **`WebDriver` must come first**: it registers the
   commands of every mixin after it, and a mixin placed before it shadows that.
6. Export the driver, options and locator classes from `__init__`, and give every public module an `__all__`.

## Testing
No server and no device are needed for the unit tests: the `appium_testkit` workspace member (never published, `testkit/README.md`)
starts any driver class against a mock server and asserts the request that was sent.

- `mock_session(AcmeDriver, AcmeOptions(), capabilities)` starts a session.
- `assert_last_wire('POST', '/session/$sessionId/execute/sync', {...})` asserts method, path and body of the last request.

Test the wire request of every command and option, the parsing of a canned response, and the clash behavior of anything you register.
Keep functional tests to one green path per driver (start a session with your options, a few commands, quit) and to behavior a mock
cannot prove; use `AppiumService` to start a server in them.

## Checklist
- [ ] own top-level package, not `appium.drivers.*` / `appium.plugins.*`
- [ ] only public core modules imported (import-linter contract)
- [ ] `WebDriver` first in the driver class bases
- [ ] `__all__` in every public module, a `py.typed` marker in the package
- [ ] wire-level unit test per command and option
