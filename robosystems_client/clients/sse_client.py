"""Core SSE (Server-Sent Events) client for RoboSystems API

Provides automatic reconnection, event replay, and type-safe event handling.
"""

import json
import time
import asyncio
from datetime import datetime
from enum import Enum
from typing import Dict, Any, Optional, Callable, Set, TYPE_CHECKING
from dataclasses import dataclass, field

from .paths import path_segment

try:
  import sseclient
except ImportError:
  sseclient = None

try:
  import httpx
except ImportError:
  httpx = None

if TYPE_CHECKING:
  if httpx:
    from httpx import Client, AsyncClient
  else:
    Client = Any
    AsyncClient = Any
else:
  Client = Any
  AsyncClient = Any


@dataclass
class SSEConfig:
  """Configuration for SSE client"""

  base_url: str
  headers: Optional[Dict[str, str]] = field(default=None, repr=False)
  max_retries: int = 5
  retry_delay: int = 1000  # milliseconds
  heartbeat_interval: int = 30000  # milliseconds
  timeout: int = 30  # seconds


@dataclass
class SSEEvent:
  """Represents an SSE event"""

  event: str
  data: Any
  id: Optional[str] = None
  retry: Optional[int] = None
  timestamp: Optional[datetime] = None

  def __post_init__(self) -> None:
    if self.timestamp is None:
      self.timestamp = datetime.now()


class EventType(Enum):
  """Standard event types from RoboSystems API"""

  OPERATION_STARTED = "operation_started"
  OPERATION_PROGRESS = "operation_progress"
  OPERATION_COMPLETED = "operation_completed"
  OPERATION_ERROR = "operation_error"
  OPERATION_CANCELLED = "operation_cancelled"
  DATA_CHUNK = "data_chunk"
  METADATA = "metadata"
  HEARTBEAT = "heartbeat"
  QUEUE_UPDATE = "queue_update"


# Sent on every open and while idle, so neither shows the stream got anywhere.
_NO_PROGRESS_EVENTS = {"connected", "keepalive"}

# The server ends a stream it will not serve with an event of this name.
_SERVER_ERROR = "error"


class _StreamInterrupted(Exception):
  """The stream ended or failed before the server said it was finished."""


def _stream_url(base_url: str, operation_id: str) -> str:
  segment = path_segment(operation_id, "operation_id")
  return f"{base_url.rstrip('/')}/v1/operations/{segment}/stream"


def _is_retryable_status(status: int) -> bool:
  return status == 429 or status >= 500


def event_error_message(err: Any) -> str:
  """Text of an ``error`` payload, whichever shape the stream emitted.

  The stream's own terminal events carry dicts (``{"message": …}`` /
  ``{"error": …}``); a stream that could not open, or whose reconnects ran
  out, emits the transport ``Exception`` itself. Handlers that assumed a
  dict raised inside ``emit`` — which only logs — and left their wait loop
  spinning with no verdict.
  """
  if isinstance(err, dict):
    return str(err.get("message", err.get("error", "Unknown error")))
  return str(err)


class SSEClient:
  """SSE client for RoboSystems API with automatic reconnection"""

  def __init__(self, config: SSEConfig) -> None:
    if not httpx:
      raise ImportError(
        "httpx is required for SSE client. Install with: pip install httpx"
      )

    self.config = config
    self.client: Optional[Client] = None
    self.reconnect_attempts = 0
    self.last_event_id: Optional[str] = None
    # Highest `sequence_number` the server has sent; reconnects resume after it.
    self.last_sequence: Optional[int] = None
    self.closed = False
    self.listeners: Dict[str, Set[Callable]] = {}
    self._response = None
    self._stream_ended = False

  def connect(self, operation_id: str, from_sequence: int = 0) -> None:
    """Connect to SSE stream for the given operation.

    Reads until the stream ends. A dropped or interrupted stream reconnects
    with backoff, resuming after the last sequence number the server sent.
    An operation id that is not a single path segment raises ``ValueError``.
    """
    _stream_url(self.config.base_url, operation_id)
    while True:
      try:
        self._connect_once(operation_id, from_sequence)
        return
      except Exception as error:
        if not self._backoff(error):
          return
        from_sequence = self._resume_from(from_sequence)

  def _connect_once(self, operation_id: str, from_sequence: int) -> None:
    url = _stream_url(self.config.base_url, operation_id)
    params = {"from_sequence": from_sequence}

    headers = {
      "Accept": "text/event-stream",
      "Cache-Control": "no-cache",
      **(self.config.headers or {}),
    }

    try:
      self.client = httpx.Client(timeout=self.config.timeout)
      self._context_manager = self.client.stream(
        "GET", url, params=params, headers=headers
      )
      self._response = self._context_manager.__enter__()

      if self._response.status_code != 200:
        status = self._response.status_code
        body = self._response.read().decode("utf-8", errors="replace")[:500]
        if _is_retryable_status(status):
          raise _StreamInterrupted(
            f"SSE connection failed: HTTP {status} {body}".strip()
          )
        self._context_manager.__exit__(None, None, None)
        self._context_manager = None
        self._response = None
        self.closed = True
        self.emit(
          "error",
          RuntimeError(f"SSE connection failed: HTTP {status} {body}".strip()),
        )
        return

      self.emit("connected", None)

      # Start processing events
      self._process_events()

      # A deploy can close the stream cleanly while the operation runs on.
      if not self.closed and not self._stream_ended:
        raise _StreamInterrupted("SSE stream ended before the operation finished")

    except Exception:
      if not self.closed:
        raise

  def _process_events(self) -> None:
    """Process incoming SSE events according to SSE specification"""
    if not self._response:
      return

    try:
      event_buffer = {"event": None, "data": [], "id": None, "retry": None}

      for line in self._response.iter_lines():
        if self.closed:
          break

        line = line.strip()

        # Empty line indicates end of event
        if not line:
          if event_buffer["data"] or event_buffer["event"]:
            self._dispatch_event(event_buffer)
          event_buffer = {"event": None, "data": [], "id": None, "retry": None}
          continue

        # Skip comment lines
        if line.startswith(":"):
          continue

        # Parse field
        if ":" in line:
          field, value = line.split(":", 1)
          field = field.strip()
          value = value.lstrip()  # Remove leading space but keep others

          if field == "data":
            event_buffer["data"].append(value)
          elif field == "event":
            event_buffer["event"] = value
          elif field == "id":
            event_buffer["id"] = value
            self.last_event_id = value
          elif field == "retry":
            try:
              event_buffer["retry"] = int(value)
            except ValueError:
              pass  # Ignore invalid retry values
        else:
          # Field with no value
          if line == "data":
            event_buffer["data"].append("")
          elif line in ["event", "id", "retry"]:
            event_buffer[line] = ""

      # Handle final event if stream ends without empty line
      if event_buffer["data"] or event_buffer["event"]:
        self._dispatch_event(event_buffer)

    except Exception:
      if not self.closed:
        raise

  def _dispatch_event(self, event_buffer: Dict[str, Any]) -> None:
    """Dispatch a complete SSE event"""
    # Join data lines with newlines as per SSE spec
    data_str = "\n".join(event_buffer["data"])

    if not data_str and not event_buffer["event"]:
      return  # Skip empty events

    event_type = event_buffer["event"] or "message"

    # Parse JSON data if possible
    parsed_data = data_str
    try:
      if data_str:
        parsed_data = json.loads(data_str)
    except json.JSONDecodeError:
      # Keep as string if not valid JSON
      pass

    if isinstance(parsed_data, dict):
      if event_type == EventType.OPERATION_ERROR.value and parsed_data.get(
        "connection_closed"
      ):
        # The server dropped this connection, not the operation: resume.
        raise _StreamInterrupted(event_error_message(parsed_data))
      sequence = parsed_data.get("sequence_number")
      if isinstance(sequence, int) and sequence > 0:
        self.last_sequence = max(self.last_sequence or 0, sequence)

    if event_type == "stream_end":
      self._stream_ended = True
    if event_type not in _NO_PROGRESS_EVENTS:
      self.reconnect_attempts = 0

    sse_event = SSEEvent(
      event=event_type,
      data=parsed_data,
      id=event_buffer["id"],
      timestamp=datetime.now(),
    )

    # Emit generic event
    self.emit("event", sse_event)

    # Emit typed event
    self.emit(event_type, parsed_data)

    # Check for completion events - just set flag, don't close from within loop
    # The loop will break on next iteration and close() will be called in finally.
    # The server's own `error` event is its answer for this stream (the
    # per-user connection cap, a stream it refuses): reconnecting would only
    # be answered the same way again.
    if event_type in [
      EventType.OPERATION_COMPLETED.value,
      EventType.OPERATION_ERROR.value,
      EventType.OPERATION_CANCELLED.value,
      _SERVER_ERROR,
    ]:
      self.closed = True

  def _backoff(self, error: Exception) -> bool:
    """Wait out the next reconnect delay; False once closed or out of retries."""
    if self.closed:
      return False

    self._release_transport()

    if self.reconnect_attempts >= self.config.max_retries:
      self.emit("max_retries_exceeded", error)
      self.close()
      return False

    self.reconnect_attempts += 1
    delay_ms = self.config.retry_delay * (2 ** (self.reconnect_attempts - 1))
    self.emit(
      "reconnecting",
      {
        "attempt": self.reconnect_attempts,
        "delay": delay_ms,
        "last_event_id": self.last_event_id,
        "last_sequence": self.last_sequence,
      },
    )
    time.sleep(delay_ms / 1000)

    # A close() during the backoff ends the reconnect.
    return not self.closed

  def _resume_from(self, from_sequence: int) -> int:
    """The `from_sequence` a reconnect asks for: just after the last event seen."""
    if self.last_sequence is not None:
      return self.last_sequence + 1
    if self.last_event_id:
      try:
        return int(self.last_event_id) + 1
      except ValueError:
        pass
    return from_sequence

  def on(self, event: str, listener: Callable[[Any], None]) -> None:
    """Add event listener"""
    if event not in self.listeners:
      self.listeners[event] = set()
    self.listeners[event].add(listener)

  def off(self, event: str, listener: Callable[[Any], None]) -> None:
    """Remove event listener"""
    if event in self.listeners:
      self.listeners[event].discard(listener)

  def emit(self, event: str, data: Any) -> None:
    """Emit event to all listeners"""
    if event in self.listeners:
      for listener in self.listeners[event]:
        try:
          listener(data)
        except Exception as e:
          # Log error but don't stop other listeners
          print(f"Error in event listener for {event}: {e}")

  def _release_transport(self) -> None:
    """Drop the current connection, leaving the client able to reconnect."""
    if hasattr(self, "_context_manager") and self._context_manager:
      try:
        self._context_manager.__exit__(None, None, None)
      except Exception:
        pass
      self._context_manager = None
    self._response = None

    if self.client:
      self.client.close()
      self.client = None

  def close(self):
    """Close the SSE connection"""
    self.closed = True
    self._release_transport()
    self.emit("closed", None)
    self.listeners.clear()

  def is_connected(self) -> bool:
    """Check if the connection is active"""
    return self.client is not None and not self.closed


class AsyncSSEClient:
  """Async version of SSE client"""

  def __init__(self, config: SSEConfig) -> None:
    if not httpx:
      raise ImportError(
        "httpx is required for async SSE client. Install with: pip install httpx"
      )

    self.config = config
    self.client: Optional[AsyncClient] = None
    self.reconnect_attempts = 0
    self.last_event_id: Optional[str] = None
    # Highest `sequence_number` the server has sent; reconnects resume after it.
    self.last_sequence: Optional[int] = None
    self.closed = False
    self.listeners: Dict[str, Set[Callable]] = {}
    self._response = None
    self._stream_ended = False

  async def connect(self, operation_id: str, from_sequence: int = 0) -> None:
    """Connect to SSE stream for the given operation (async).

    Reads until the stream ends. A dropped or interrupted stream reconnects
    with backoff, resuming after the last sequence number the server sent.
    An operation id that is not a single path segment raises ``ValueError``.
    """
    _stream_url(self.config.base_url, operation_id)
    while True:
      try:
        await self._connect_once(operation_id, from_sequence)
        return
      except Exception as error:
        if not await self._backoff(error):
          return
        from_sequence = self._resume_from(from_sequence)

  async def _connect_once(self, operation_id: str, from_sequence: int) -> None:
    url = _stream_url(self.config.base_url, operation_id)
    params = {"from_sequence": from_sequence}

    headers = {
      "Accept": "text/event-stream",
      "Cache-Control": "no-cache",
      **(self.config.headers or {}),
    }

    try:
      self.client = httpx.AsyncClient(timeout=self.config.timeout)
      self._context_manager = self.client.stream(
        "GET", url, params=params, headers=headers
      )
      self._response = await self._context_manager.__aenter__()

      if self._response.status_code != 200:
        status = self._response.status_code
        body = (await self._response.aread()).decode("utf-8", errors="replace")[:500]
        if _is_retryable_status(status):
          raise _StreamInterrupted(
            f"SSE connection failed: HTTP {status} {body}".strip()
          )
        await self._context_manager.__aexit__(None, None, None)
        self._context_manager = None
        self._response = None
        self.closed = True
        self.emit(
          "error",
          RuntimeError(f"SSE connection failed: HTTP {status} {body}".strip()),
        )
        return

      self.emit("connected", None)

      # Start processing events
      await self._process_events()

      # A deploy can close the stream cleanly while the operation runs on.
      if not self.closed and not self._stream_ended:
        raise _StreamInterrupted("SSE stream ended before the operation finished")

    except Exception:
      if not self.closed:
        raise

  async def _process_events(self) -> None:
    """Process incoming SSE events according to SSE specification (async)"""
    if not self._response:
      return

    try:
      event_buffer = {"event": None, "data": [], "id": None, "retry": None}

      async for line in self._response.aiter_lines():
        if self.closed:
          break

        line = line.strip()

        # Empty line indicates end of event
        if not line:
          if event_buffer["data"] or event_buffer["event"]:
            self._dispatch_event(event_buffer)
          event_buffer = {"event": None, "data": [], "id": None, "retry": None}
          continue

        # Skip comment lines
        if line.startswith(":"):
          continue

        # Parse field
        if ":" in line:
          field, value = line.split(":", 1)
          field = field.strip()
          value = value.lstrip()

          if field == "data":
            event_buffer["data"].append(value)
          elif field == "event":
            event_buffer["event"] = value
          elif field == "id":
            event_buffer["id"] = value
            self.last_event_id = value
          elif field == "retry":
            try:
              event_buffer["retry"] = int(value)
            except ValueError:
              pass
        else:
          # Field with no value
          if line == "data":
            event_buffer["data"].append("")
          elif line in ["event", "id", "retry"]:
            event_buffer[line] = ""

      # Handle final event if stream ends without empty line
      if event_buffer["data"] or event_buffer["event"]:
        self._dispatch_event(event_buffer)

    except Exception:
      if not self.closed:
        raise

  def _dispatch_event(self, event_buffer: Dict[str, Any]):
    """Dispatch a complete SSE event (same as sync version)"""
    # Join data lines with newlines as per SSE spec
    data_str = "\n".join(event_buffer["data"])

    if not data_str and not event_buffer["event"]:
      return  # Skip empty events

    event_type = event_buffer["event"] or "message"

    # Parse JSON data if possible
    parsed_data = data_str
    try:
      if data_str:
        parsed_data = json.loads(data_str)
    except json.JSONDecodeError:
      # Keep as string if not valid JSON
      pass

    if isinstance(parsed_data, dict):
      if event_type == EventType.OPERATION_ERROR.value and parsed_data.get(
        "connection_closed"
      ):
        # The server dropped this connection, not the operation: resume.
        raise _StreamInterrupted(event_error_message(parsed_data))
      sequence = parsed_data.get("sequence_number")
      if isinstance(sequence, int) and sequence > 0:
        self.last_sequence = max(self.last_sequence or 0, sequence)

    if event_type == "stream_end":
      self._stream_ended = True
    if event_type not in _NO_PROGRESS_EVENTS:
      self.reconnect_attempts = 0

    sse_event = SSEEvent(
      event=event_type,
      data=parsed_data,
      id=event_buffer["id"],
      timestamp=datetime.now(),
    )

    # Emit generic event
    self.emit("event", sse_event)

    # Emit typed event
    self.emit(event_type, parsed_data)

    # Check for completion events - just set flag, don't close from within loop
    # The loop will break on next iteration and close() will be called in finally.
    # The server's own `error` event is its answer for this stream (the
    # per-user connection cap, a stream it refuses): reconnecting would only
    # be answered the same way again.
    if event_type in [
      EventType.OPERATION_COMPLETED.value,
      EventType.OPERATION_ERROR.value,
      EventType.OPERATION_CANCELLED.value,
      _SERVER_ERROR,
    ]:
      self.closed = True

  async def _backoff(self, error: Exception) -> bool:
    """Wait out the next reconnect delay; False once closed or out of retries."""
    if self.closed:
      return False

    await self._release_transport()

    if self.reconnect_attempts >= self.config.max_retries:
      self.emit("max_retries_exceeded", error)
      await self.close()
      return False

    self.reconnect_attempts += 1
    delay_ms = self.config.retry_delay * (2 ** (self.reconnect_attempts - 1))
    self.emit(
      "reconnecting",
      {
        "attempt": self.reconnect_attempts,
        "delay": delay_ms,
        "last_event_id": self.last_event_id,
        "last_sequence": self.last_sequence,
      },
    )
    await asyncio.sleep(delay_ms / 1000)

    # A close() during the backoff ends the reconnect.
    return not self.closed

  def _resume_from(self, from_sequence: int) -> int:
    """The `from_sequence` a reconnect asks for: just after the last event seen."""
    if self.last_sequence is not None:
      return self.last_sequence + 1
    if self.last_event_id:
      try:
        return int(self.last_event_id) + 1
      except ValueError:
        pass
    return from_sequence

  def on(self, event: str, listener: Callable[[Any], None]) -> None:
    """Add event listener"""
    if event not in self.listeners:
      self.listeners[event] = set()
    self.listeners[event].add(listener)

  def off(self, event: str, listener: Callable[[Any], None]) -> None:
    """Remove event listener"""
    if event in self.listeners:
      self.listeners[event].discard(listener)

  def emit(self, event: str, data: Any) -> None:
    """Emit event to all listeners"""
    if event in self.listeners:
      for listener in self.listeners[event]:
        try:
          listener(data)
        except Exception as e:
          print(f"Error in event listener for {event}: {e}")

  async def _release_transport(self) -> None:
    """Drop the current connection, leaving the client able to reconnect."""
    if hasattr(self, "_context_manager") and self._context_manager:
      try:
        await self._context_manager.__aexit__(None, None, None)
      except Exception:
        pass
      self._context_manager = None
    self._response = None

    if self.client:
      await self.client.aclose()
      self.client = None

  async def close(self):
    """Close the SSE connection (async)"""
    self.closed = True
    await self._release_transport()
    self.emit("closed", None)
    self.listeners.clear()

  def is_connected(self) -> bool:
    """Check if the connection is active"""
    return self.client is not None and not self.closed
