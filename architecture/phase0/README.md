# Phase 0 inventory (python-client modular architecture)

`inventory.tsv`: 804 rows = 338 modules + 304 classes + 3 function groups + 159 sub-rows (AppiumBy strategies, MobileCommand
constants, mixin methods, FlutterCommand methods). Columns: path, symbol, tag, target, server_window, status, evidence, note.
Single-driver tags carry no `(copies)` suffix; `split` = members go to different destinations (explained in note).

## Method
- Skeleton by `ast` walk of `appium/` (beta @ 6.7.3); module rows are derived from their classes; option mixins were classified by
  script (class graph -> which Options classes include it, cap name looked up in each driver's constraints files for latest, prev, old),
  then device mixins, locators, routes, settings and plugins were verified by reading driver code (3 reviewers: Android, Apple,
  Win/Gecko/Flutter) and merged into one table. Scripts and snapshots live in a scratch dir and are not committed; evidence cells allow re-checking.
- Snapshots via `git archive` of the upstream default branch after `git fetch` (most checkouts were on feature branches, so only the clean
  default-branch ones, mac2/wincore/chromium, were fast-forwarded). Window: in latest and prev = `3+4`; latest only = `4 only`; prev only = `3 only`; old only = `2-only`.
- Evidence column = `repo@sha7:file` (latest) and `repo@tag:file` (prev/old). Base-driver route tables were diffed 3.9.1 -> 4.1.0.

Checkouts (upstream default branch @ sha7, version; prev = last Appium-3 release):
appium 9da5fec (4.1.0, base-driver 11.0.3; prev appium@3.9.1) | uiautomator2 4ef2ad1 (10.8.0; v8.7.3) | espresso 3072cc2 (11.3.0; v9.3.13) |
appium-android driver-lib 0c18332 (16.4.2; npm 14.2.6) | xcuitest 827b353 (13.9.3; v12.22.8) | mac2 c840f44 (5.3.0; v4.6.1) | wincore ac219b0 (6.2.0; v3.3.2) |
safari 30a294c (6.1.0; v5.0.11) | geckodriver 0e54416 (4.0.8; v3.0.18) | chromium c2a2f56 (5.1.2; v3.2.0) | flutter-integration 3bfcba8 (2.0.3, peer
appium ^3.0.0, no prev; no local checkout, shallow clone of GitHub HEAD). Old (Appium 2) tags were used only to tell `2-only` from `never supported`.

## Counts
All rows by tag: core 102, split 26, driver single 355, driver copies 314, plugin:images 4, plugin:execute_driver 3.
Class rows (304): core 32, driver single 156, driver copies 107, split 7, plugin 2; per driver (class rows): uiautomator2 110,
espresso 112, xcuitest 103, wincore 26, mac2 15, safari 11, flutter_integration 8, gecko 6. Window: 3+4 628, n/a 113, 3 only 47 (23 Flutter,
the rest see decisions), 2-only 14, 4 only 2. Status: supported 727, removed/deprecated 74, never supported 3. `target` = drop on 66 rows.

## Findings requested
- (a) Flutter gaps (confirmed against upstream): no `flutter: launchApp` wrapper (9 of 10 methods wrapped); no `-flutter descendant/ancestor`
  in `FlutterFinder`. Extra: no mixins for `address`/`launchTimeout`; `flutterEnableMockCamera`/`flutterElementWaitTimeout` exist only in upstream
  README/test configs (keep mixins); no UiAutomator2/XCUITest-only call in the Flutter code; `merge()` contract is in the Flutter rows.
- (b) Copied into BOTH Android modules: 104 class rows (66 common + 3 uia2-dir mixins that espresso also honours: disableWindowAnimation,
  skipDeviceInitialization, skipServerInstallation; 10 `extensions/android` files incl. nativekey; Applications, Clipboard, DeviceTime, RemoteFS,
  ScreenRecord, Keyboard, HardwareActions, Location). One side only: uia2 `MjpegScreenshotUrl` (EspressoOptions inherits it today: do not copy),
  `MjpegServerPort`, 3 `Uiautomator2Server*Timeout`; espresso 7 mixins in `espresso/`; `Common.open_notifications` and `ExecuteMobileCommand.battery_info`
  uia2 only; `-android predicate/class chain/uiautomator` uia2, `viewtag/datamatcher/viewmatcher/text` espresso. D8 "copy the whole layer" is not literal.
- (c) PEP 420: `appium/__init__.py` has only a docstring (no exports), so deleting it loses just `appium.__doc__`; `from appium import webdriver|version`
  works (spike-namespace.md). Breaking exports: `options/android/__init__` (Espresso+UiAutomator2) and `options/ios/__init__` (Safari+XCUITest) and
  `options/windows/__init__` (Wincore+Windows) couple several drivers; `webdriver/webdriver.py` imports `extensions.android.*` (9 core->driver imports,
  the 9 baseline entries) and `appiumby.py` holds 36 platform names; wincore imports 4 types from legacy `options/windows/windows`;
  `options/__init__.py` is empty although the README imports from it.
