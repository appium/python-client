# Events and Logs

## Events

The server records a timing for every command and lets you add your own events, so that a test can measure where the time goes.

```python
--8<-- "events_logs.py:events"
```

- `log_event(vendor, event)` records a custom event on the server. The name of the event is `vendor:event`.
- `get_events(type=None)` returns the events of the session as a dictionary: `commands` is a list with the name of each command and its
  `startTime` and `endTime`, and every other key is the name of an event with the list of its timestamps (milliseconds). Pass a list of
  event names to get only those.
- `driver.events` returns the same information as a property. It returns an empty dictionary, and logs a warning, when it cannot read the
  events.

### Appium 3 and 4

On Appium 3, `driver.events` reads the timings that are included in the session details, when the `appium:eventTimings` capability is on
(`options.event_timings = True`). On Appium 4 it reads the dedicated events endpoint, which needs no capability. On both versions
`driver.get_events()` queries that endpoint directly.

To read the capabilities that the server returned at session creation, use `driver.capabilities`. To query the server again, use
`driver.execute(AppiumCommand.GET_CAPABILITIES)['value']`.

## Logs

The server drivers collect device and driver logs. `log_types` lists what this session supports and `get_log(type)` returns the entries
that came since the last call, each a dictionary with `timestamp`, `level` and `message`:

```python
--8<-- "events_logs.py:logs"
```

Which log types exist depends on the driver, for example `logcat` and `server` on Android and `syslog`, `crashlog` and `server` on iOS:
the reference of the server driver describes them. Reading a log clears it on the server, so keep what you read.

## See Also

- [Settings and contexts](../concepts/settings-and-contexts.md)
- [`LogEvent`][appium.webdriver.extensions.log_event.LogEvent] and [`Logs`][appium.webdriver.extensions.logs.Logs] in the API reference
