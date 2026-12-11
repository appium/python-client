# Local Appium Server

[`AppiumService`][appium.webdriver.appium_service.AppiumService] starts the Appium server on your machine and stops it again, so that a
test run needs no manual step. It starts the server as a subprocess: Node.js, npm and Appium have to be installed (`npm install -g appium`).

```python
--8<-- "local_server.py:start"
```

- `start(**kwargs)` returns the `subprocess.Popen` of the server. If the service is running already, it is stopped first.
- `args` are the arguments of `appium server`: the address, the port, the base path, the plugins and the insecure features. The service
  reads `--address`, `--port` and `--base-path` (and the SSL arguments) from them to know where to wait. The defaults are
  `127.0.0.1:4723` and the base path `/`; for Appium 1 pass `['--base-path', '/wd/hub']`.
- `timeout_ms` is how long `start` waits until the server answers `/status` (60 seconds by default). With zero or a negative number it
  does not wait, and only checks that the process is running.
- `is_running` is whether the process is alive, `is_listening` whether it answers `/status`.
- `stop(timeout=5.5)` terminates the server, kills it when it does not finish within the timeout, and returns whether it was running.
  Calling it on a stopped service is a no-op.

## In a Test Suite

One server for the whole run is usually enough: start it in a session-scoped fixture.

```python
--8<-- "local_server.py:fixture"
```

## Options

```python
--8<-- "local_server.py:options"
```

- `env` is the environment of the server. When you give it, it replaces the one of your process, so it has to contain what the server
  needs (`PATH`, `ANDROID_HOME`, ...).
- `node`, `npm` and `main_script` are the paths of the Node.js executable, of npm and of Appium's `main.js`. By default the service
  finds Node.js and npm on the `PATH` and Appium in the global `node_modules`, then in the local one.
- `stdout` and `stderr` are passed to `subprocess.Popen`. By default they are pipes (`DEVNULL` on Windows, because of
  [#534](https://github.com/appium/python-client/issues/534)). If a pipe is full the server blocks, so read the output or discard it
  when the server logs a lot.

## When the Server Does Not Start

`start` raises `AppiumServiceError` with the reason and, when `stderr` is a pipe, the output of the server:

```python
--8<-- "local_server.py:failure"
```

| Message | What to check |
|---|---|
| `NodeJS main executable cannot be found` | Node.js is installed and on the `PATH` of the process that runs the test, or pass `node` |
| `Node Package Manager executable cannot be found` | npm is installed and on the `PATH`, or pass `npm` |
| `Appium server process is unable to start` | `node`, `npm` and `main_script` are right; Appium is installed (`appium --version`) |
| `Appium server has started but is not listening on <url>` | `--address`, `--port` and `--base-path` in `args` are the ones the server really uses, and nothing else holds the port; raise `timeout_ms` for a slow machine |

## See Also

- [First session](../getting-started/first-session.md), [Connection](connection.md)
- [`AppiumService`][appium.webdriver.appium_service.AppiumService] in the API reference
