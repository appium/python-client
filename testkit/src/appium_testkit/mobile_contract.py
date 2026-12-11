"""A table-driven wire contract for `mobile:` commands: each case calls a driver method and states the script and
arguments the server must receive. Run it inside a test decorated with `@httpretty.activate`."""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import httpretty

from appium_testkit.mock_server import SESSION_ID, appium_command
from appium_testkit.wire import assert_last_wire

__all__ = ['Case', 'run_case']


@dataclass(frozen=True)
class Case:
    id: str
    call: Callable[[Any], Any]
    script: str
    args: list[Any] = field(default_factory=list)
    response: Any = None
    result: Any = None  # compared with the return value of `call` unless `check_result` is False
    check_result: bool = True
    only: tuple[str, ...] = ()  # drivers that implement it; empty means both
    before: tuple[str, list[Any]] | None = None  # the script and args of the request before the last one


def run_case(driver: Any, case: Case) -> None:
    """Run one case inside a test decorated with `@httpretty.activate`"""
    httpretty.register_uri(
        httpretty.POST, appium_command(f'/session/{SESSION_ID}/execute/sync'), body=json.dumps({'value': case.response})
    )
    result = case.call(driver)
    assert_last_wire('POST', '/session/$sessionId/execute/sync', {'script': case.script, 'args': case.args})
    if case.before:
        # httpretty records every POST twice: drop the consecutive duplicates before looking back
        bodies = [r.body for r in httpretty.latest_requests()]
        distinct = [b for i, b in enumerate(bodies) if i == 0 or b != bodies[i - 1]]
        previous = json.loads(distinct[-2].decode('utf-8'))
        assert (previous['script'], previous['args']) == case.before
    if case.check_result:
        assert result == case.result
