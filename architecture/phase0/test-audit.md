# Phase 0 test audit (unit vs functional)

Method (see "Test strategy" in the plan). Measured on `beta` @ 6.7.3: 589 unit tests, 98% line coverage; 19 functional tests in 9 files.
- `test-audit-unit.tsv`: every public class member in `appium/` with its line coverage (unit suite), the number of unit tests that
  reference it, how many of those assert the wire (`last_request`, request body, `assert_called*`), a verdict and the inventory tag/target.
  Verdicts: `covered` (a referencing test asserts the wire), `covered-generic` (option mixins, checked by the reflective
  `all_options_test.py`), `executed-not-asserted` (referenced, no wire assertion: review, getters asserted by value are fine),
  `executed-indirectly` (run but no test names it: the real gaps). Heuristic by name: false positives are possible, use it as a work list.
- `test-audit.tsv`: every functional test tagged `green-path | client-owned | duplicate | broken`, with its unit counterpart and action.

## Unit gaps (closed at the end, in the Test alignment phase, after the re-architecture)
Line coverage is high, the gaps are in wire assertions:
- Flutter: `FlutterCommand.perform_long_press` (20% covered, only functional test), `execute_flutter_command`, `FlutterFinder.by_*`/`as_args` (50%).
- Core: `AppiumLocatorConverter.convert`, `WebDriver.start_session` (82%), `create_web_element`, `WebElement.add_commands`,
  `ExtensionBase.add_command/method_name` (the extension API is the thing Phase 1 rewrites, so cover it first: per-instance isolation, clash policy),
  `AppiumService.is_listening` (62%) / `wait_activity` (67%), `Clipboard.get_clipboard*` (20-50%).
- Referenced but not wire-asserted (review list, 30 members): context, settings, device_time, hw_actions, keyboard, location, network, display,
  system_bars, performance getters; `AppiumService.start/stop`; `MobileErrorHandler.check_response`.
- `CanExecuteScripts.pin_script/unpin/get_pinned_scripts/execute_async_script`: protocol stubs, no test needed unless they get an implementation.
- Options: covered by one reflective test that derives the expected wire key from the property name. That cannot catch a name that is wrong
  versus the driver, which the inventory (latest driver code) now covers; keep the reflective test and run it per driver module in Phase 2.

## Functional tests (19 tests -> 8 to keep)
- 14 duplicates of existing unit tests (Flutter 11, mac2 2, xcuitest navigation 1): delete or fold into a green path; one Flutter scroll test stays as
  the Flutter green path. One has a unit gap to close first (`perform_long_press`).
- Keep: uiautomator2 green path (`chrome_tests`), xcuitest green path (`safari_tests` merged), wincore, one flutter green path, flutter camera
  mocking (client-owned file encoding), `AppiumService` start/stop, `Remote.attach_to`.
- `bidi_tests::test_bidi_log` is skipped on CI (flaky): fix or delete.
- Missing green paths (Test alignment phase, at the end): espresso, gecko, chromium, safari (desktop), mac2 (tests exist, no CI job), execute-driver (the plugin is installed in
  the Android job but nothing uses it), images, storage.
- Housekeeping: the functional files are named `*_tests.py` (not collected by default) and invoked by path from the workflow; the Test alignment phase renames
  them to `*_test.py` under `tests/functional/` with a `functional` marker. Android functional files that need no device (`appium_service`,
  `attach_to`) move to a core server-only job.
