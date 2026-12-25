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

from typing import Any

from typing_extensions import Self

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

from ._common import without_none

__all__ = ['MediaStream']


class MediaStream(CanExecuteScripts):
    def start_media_stream(  # noqa: PLR0913 - one argument per parameter of the command
        self,
        kind: str | None = None,
        *,
        fps: int | None = None,
        quality: int | None = None,
        scale: int | None = None,
        display_id: str | None = None,
        idle_heartbeat_ms: int | None = None,
        codec: str | None = None,
        bitrate: int | None = None,
        batch_ms: int | None = None,
        audio: bool | None = None,
    ) -> dict[str, Any]:
        """Starts streaming the screen in `appium:mediaStream.*` BiDi events; subscribe to them first.

        Args:
            kind: `jpeg` (default) or `video`
            fps: The most pictures per second
            quality: `jpeg` only, 1 to 100
            scale: Size in percent of the display, 1 to 100
            display_id: The display to stream; the whole screen without it
            idle_heartbeat_ms: `jpeg` only: resend an unchanged picture after this time; 0 is off
            codec: `video` only: `h264`
            bitrate: `video` only: bits per second
            batch_ms: `video` only: send units that come within this time in one event
            audio: `video` only: add a track of the default audio output

        Returns:
            The description of the stream, with its `streamId`
        """
        args = without_none(
            kind=kind,
            fps=fps,
            quality=quality,
            scale=scale,
            displayId=display_id,
            idleHeartbeatMs=idle_heartbeat_ms,
            codec=codec,
            bitrate=bitrate,
            batchMs=batch_ms,
            audio=audio,
        )
        return self.execute_script('linux: startMediaStream', args)

    def stop_media_stream(self, stream_id: str) -> Self:
        """Stops the stream; stopping one that has ended does nothing."""
        self.execute_script('linux: stopMediaStream', {'streamId': stream_id})
        return self

    def get_media_stream_capabilities(self) -> dict[str, Any]:
        """Tells what `start_media_stream` can stream: `kinds`, `audio`, `codecs` and why something is missing."""
        return self.execute_script('linux: getMediaStreamCapabilities')
