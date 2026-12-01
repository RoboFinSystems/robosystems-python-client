"""Unit tests for SSEClient operational logic.

Covers: connection, event processing, reconnection/retry, heartbeat,
completion-event auto-close, and close/cleanup. Dataclass and listener
tests already exist in extensions/tests/test_unit.py.
"""

import asyncio
import json

import httpx
import pytest
from unittest.mock import Mock, patch, MagicMock
from robosystems_client.clients.sse_client import (
  AsyncSSEClient,
  SSEClient,
  SSEConfig,
)


@pytest.fixture
def sse_config():
  return SSEConfig(
    base_url="http://localhost:8000",
    headers={"X-API-Key": "test-key"},
    max_retries=3,
    retry_delay=100,
    timeout=10,
  )


@pytest.fixture
def sse_client(sse_config):
  return SSEClient(sse_config)


# ── Event processing ────────────────────────────────────────────────


@pytest.mark.unit
class TestProcessEvents:
  """Test _process_events with mocked SSE streams."""

  def _make_client_with_lines(self, sse_config, lines):
    """Create an SSEClient with a fake response that yields lines."""
    client = SSEClient(sse_config)
    mock_response = Mock()
    mock_response.iter_lines.return_value = iter(lines)
    client._response = mock_response
    client.closed = False
    return client

  def test_simple_event(self, sse_config):
    """Test processing a single complete event."""
    lines = [
      "event: operation_progress",
      'data: {"message": "Working"}',
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("operation_progress", lambda d: events.append(d))

    client._process_events()

    assert len(events) == 1
    assert events[0] == {"message": "Working"}

  def test_multiline_data(self, sse_config):
    """Test multiline data is joined with newlines."""
    lines = [
      "event: data_chunk",
      'data: {"rows": [',
      'data:   {"id": 1}',
      "data: ]}",
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("data_chunk", lambda d: events.append(d))

    client._process_events()

    assert len(events) == 1
    assert events[0] == {"rows": [{"id": 1}]}

  def test_comment_lines_skipped(self, sse_config):
    """Test that comment lines (starting with :) are skipped."""
    lines = [
      ": this is a comment",
      "event: operation_progress",
      'data: {"message": "hello"}',
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("operation_progress", lambda d: events.append(d))

    client._process_events()

    assert len(events) == 1

  def test_id_field_tracked(self, sse_config):
    """Test that id field is tracked for reconnection."""
    lines = [
      "event: operation_progress",
      'data: {"message": "step 1"}',
      "id: 42",
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    client._process_events()

    assert client.last_event_id == "42"

  def test_retry_field_parsed(self, sse_config):
    """Test retry field is parsed from events."""
    lines = [
      "event: operation_progress",
      'data: {"message": "retry test"}',
      "retry: 5000",
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    # The retry value is parsed in the event buffer but not stored on client
    # Just verify it doesn't crash
    client._process_events()

  def test_invalid_retry_ignored(self, sse_config):
    """Test invalid retry value is silently ignored."""
    lines = [
      "event: operation_progress",
      'data: {"message": "test"}',
      "retry: not-a-number",
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    client._process_events()  # Should not raise

  def test_multiple_events(self, sse_config):
    """Test processing multiple events in sequence."""
    lines = [
      "event: operation_progress",
      'data: {"message": "step 1"}',
      "",
      "event: operation_progress",
      'data: {"message": "step 2"}',
      "",
      "event: operation_completed",
      'data: {"result": {"done": true}}',
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    progress = []
    completed = []
    client.on("operation_progress", lambda d: progress.append(d))
    client.on("operation_completed", lambda d: completed.append(d))

    client._process_events()

    assert len(progress) == 2
    assert len(completed) == 1

  def test_default_event_type_is_message(self, sse_config):
    """Test events without event: field default to 'message'."""
    lines = [
      'data: {"hello": "world"}',
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("message", lambda d: events.append(d))

    client._process_events()

    assert len(events) == 1
    assert events[0] == {"hello": "world"}

  def test_non_json_data_kept_as_string(self, sse_config):
    """Test that non-JSON data is kept as a string."""
    lines = [
      "event: operation_progress",
      "data: plain text message",
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("operation_progress", lambda d: events.append(d))

    client._process_events()

    assert events[0] == "plain text message"

  def test_final_event_without_trailing_newline(self, sse_config):
    """Test that a final event is dispatched even without trailing empty line."""
    lines = [
      "event: operation_completed",
      'data: {"result": {}}',
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("operation_completed", lambda d: events.append(d))

    client._process_events()

    assert len(events) == 1

  def test_closed_flag_stops_processing(self, sse_config):
    """Test that setting closed=True mid-stream stops processing."""
    call_count = 0

    def close_on_second(data):
      nonlocal call_count
      call_count += 1

    lines = [
      "event: operation_progress",
      'data: {"message": "first"}',
      "",
      "event: operation_progress",
      'data: {"message": "second"}',
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    client.on("operation_progress", close_on_second)

    # Close after first event dispatch
    original_dispatch = client._dispatch_event

    def dispatch_and_close(buf):
      original_dispatch(buf)
      client.closed = True

    client._dispatch_event = dispatch_and_close
    client._process_events()

    assert call_count == 1

  def test_data_field_with_no_value(self, sse_config):
    """Test 'data' line without colon appends empty string."""
    lines = [
      "event: operation_progress",
      "data",
      "",
    ]
    client = self._make_client_with_lines(sse_config, lines)
    events = []
    client.on("operation_progress", lambda d: events.append(d))

    client._process_events()

    assert len(events) == 1
    assert events[0] == ""  # Empty string, not JSON


# ── Completion auto-close ────────────────────────────────────────────


@pytest.mark.unit
class TestCompletionAutoClose:
  """Test that terminal events set closed flag."""

  def _dispatch(self, sse_config, event_type):
    client = SSEClient(sse_config)
    buf = {"event": event_type, "data": ["{}"], "id": None, "retry": None}
    client._dispatch_event(buf)
    return client.closed

  def test_completed_sets_closed(self, sse_config):
    assert self._dispatch(sse_config, "operation_completed") is True

  def test_error_sets_closed(self, sse_config):
    assert self._dispatch(sse_config, "operation_error") is True

  def test_cancelled_sets_closed(self, sse_config):
    assert self._dispatch(sse_config, "operation_cancelled") is True

  def test_progress_does_not_close(self, sse_config):
    assert self._dispatch(sse_config, "operation_progress") is False

  def test_data_chunk_does_not_close(self, sse_config):
    assert self._dispatch(sse_config, "data_chunk") is False


# ── Reconnection / retry ────────────────────────────────────────────


@pytest.mark.unit
class TestReconnection:
  """Test the reconnect loop: backoff, resume point, give-up."""

  @patch("robosystems_client.clients.sse_client.time.sleep")
  @patch("robosystems_client.clients.sse_client.httpx")
  def test_retry_with_backoff(self, mock_httpx, mock_sleep, sse_config):
    """Test exponential backoff on retry."""
    # Make httpx.Client always raise to trigger retry chain
    mock_httpx.Client.side_effect = Exception("connection refused")

    client = SSEClient(sse_config)

    reconnect_events = []
    exceeded_events = []
    client.on("reconnecting", lambda d: reconnect_events.append(d))
    client.on("max_retries_exceeded", lambda d: exceeded_events.append(d))

    # connect → fail → backoff → retry connect → fail → ... → max retries
    client.connect("op-1")

    # Should have attempted max_retries reconnections
    assert len(reconnect_events) == sse_config.max_retries
    assert len(exceeded_events) == 1

    # Verify backoff: delays should double each time
    # retry_delay=100ms, so: 100ms, 200ms, 400ms → sleep(0.1), sleep(0.2), sleep(0.4)
    sleep_calls = [call.args[0] for call in mock_sleep.call_args_list]
    assert sleep_calls[0] == pytest.approx(0.1)
    assert sleep_calls[1] == pytest.approx(0.2)
    assert sleep_calls[2] == pytest.approx(0.4)

  def test_max_retries_exceeded_emits_event(self, sse_config):
    """Test that exceeding max retries emits event and closes."""
    sse_config.max_retries = 0  # No retries allowed
    client = SSEClient(sse_config)

    exceeded_events = []
    client.on("max_retries_exceeded", lambda d: exceeded_events.append(d))

    assert client._backoff(Exception("fail")) is False

    assert len(exceeded_events) == 1
    assert client.closed is True

  def test_resume_after_last_sequence_number(self, sse_config):
    """The server sends no `id:`; the sequence travels in the event data."""
    client = SSEClient(sse_config)
    client._dispatch_event(
      {"event": "operation_progress", "data": ['{"sequence_number": 7}'], "id": None}
    )
    client._dispatch_event(
      {"event": "operation_progress", "data": ['{"sequence_number": 4}'], "id": None}
    )

    assert client._resume_from(0) == 8

  def test_resume_from_last_event_id(self, sse_config):
    """Test reconnection resumes from last_event_id."""
    client = SSEClient(sse_config)
    client.last_event_id = "10"

    assert client._resume_from(0) == 11  # last_event_id + 1

  def test_resume_with_non_numeric_event_id(self, sse_config):
    """Test reconnection falls back to from_sequence for non-numeric IDs."""
    client = SSEClient(sse_config)
    client.last_event_id = "not-a-number"

    assert client._resume_from(5) == 5  # Falls back to from_sequence

  @patch("robosystems_client.clients.sse_client.time.sleep")
  def test_reconnect_resumes_after_the_last_sequence(self, mock_sleep, sse_config):
    """A dropped stream reconnects asking for the events after the last seen."""
    sse_config.max_retries = 1
    client = SSEClient(sse_config)
    calls = []

    def attempt(op, seq):
      calls.append(seq)
      if len(calls) == 1:
        client.last_sequence = 12
        raise RuntimeError("dropped")

    with patch.object(client, "_connect_once", side_effect=attempt):
      client.connect("op-1")

    assert calls == [0, 13]

  def test_connection_closed_error_is_not_the_operations_verdict(self, sse_config):
    """The server dropping a slow connection reconnects; it is not a failure."""
    client = SSEClient(sse_config)
    seen = []
    client.on("operation_error", seen.append)

    with pytest.raises(Exception, match="Queue overflow"):
      client._dispatch_event(
        {
          "event": "operation_error",
          "data": ['{"error": "Queue overflow", "connection_closed": true}'],
          "id": None,
        }
      )

    assert seen == []
    assert client.closed is False

  @patch("robosystems_client.clients.sse_client.time.sleep")
  def test_many_reconnects_do_not_grow_the_stack(self, mock_sleep, sse_config):
    """Progress resets the retry budget; reconnects must stay a loop."""
    import sys

    sse_config.max_retries = 1
    client = SSEClient(sse_config)
    attempts = 0

    def attempt(op, seq):
      nonlocal attempts
      attempts += 1
      if attempts > sys.getrecursionlimit():
        return
      client.reconnect_attempts = 0  # what a progress event does
      raise RuntimeError("dropped")

    with patch.object(client, "_connect_once", side_effect=attempt):
      client.connect("op-1")

    assert attempts > sys.getrecursionlimit()

  def test_no_retry_when_closed(self, sse_config):
    """Test no retry when client is already closed."""
    client = SSEClient(sse_config)
    client.closed = True

    reconnect_events = []
    client.on("reconnecting", lambda d: reconnect_events.append(d))

    assert client._backoff(Exception("fail")) is False

    assert len(reconnect_events) == 0


# ── Connect ──────────────────────────────────────────────────────────


@pytest.mark.unit
class TestConnect:
  """Test connect method."""

  @patch("robosystems_client.clients.sse_client.httpx")
  def test_connect_sets_up_stream(self, mock_httpx, sse_config):
    """Test connect creates httpx client and starts streaming."""
    mock_http_client = MagicMock()
    mock_context = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.iter_lines.return_value = iter(
      [
        "event: operation_completed",
        'data: {"result": {}}',
        "",
      ]
    )
    mock_context.__enter__ = Mock(return_value=mock_response)
    mock_http_client.stream.return_value = mock_context
    mock_httpx.Client.return_value = mock_http_client

    client = SSEClient(sse_config)
    connected_events = []
    client.on("connected", lambda d: connected_events.append(d))

    client.connect("op-123")

    assert len(connected_events) == 1
    assert client.reconnect_attempts == 0

  @patch("robosystems_client.clients.sse_client.httpx")
  def test_connect_non_200_emits_error_without_retry(self, mock_httpx, sse_config):
    """A non-200 status must emit an error and not enter the event loop.

    Regression test: before this check, a 401 would cause connect() to fall
    through to iter_lines() on an empty body, return silently, and leave any
    caller spinning in a wait-for-completion loop forever.
    """
    mock_http_client = MagicMock()
    mock_context = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.read.return_value = b'{"detail": "Not authenticated"}'
    mock_context.__enter__ = Mock(return_value=mock_response)
    mock_http_client.stream.return_value = mock_context
    mock_httpx.Client.return_value = mock_http_client

    client = SSEClient(sse_config)
    errors: list = []
    connected: list = []
    client.on("error", lambda e: errors.append(e))
    client.on("connected", lambda d: connected.append(d))

    client.connect("op-123")

    # Never entered the event loop / never emitted connected.
    assert connected == []
    # Error event surfaced with status and body.
    assert len(errors) == 1
    assert "HTTP 401" in str(errors[0])
    # iter_lines was never called — we bailed before the read loop.
    mock_response.iter_lines.assert_not_called()
    assert client.closed is True

  @patch("robosystems_client.clients.sse_client.httpx")
  def test_connect_error_triggers_retry(self, mock_httpx, sse_config):
    """Test that connection error triggers _handle_error."""
    sse_config.max_retries = 0  # Don't actually retry
    mock_httpx.Client.side_effect = Exception("Connection refused")

    client = SSEClient(sse_config)
    exceeded = []
    client.on("max_retries_exceeded", lambda d: exceeded.append(d))

    client.connect("op-123")

    assert len(exceeded) == 1


# ── Close / cleanup ─────────────────────────────────────────────────


@pytest.mark.unit
class TestClose:
  """Test close and cleanup."""

  def test_close_clears_listeners(self, sse_config):
    """Test close removes all listeners."""
    client = SSEClient(sse_config)
    client.on("test", lambda d: None)
    assert len(client.listeners) > 0

    client.close()

    assert len(client.listeners) == 0
    assert client.closed is True

  def test_close_emits_closed_event(self, sse_config):
    """Test close emits 'closed' event before clearing listeners."""
    client = SSEClient(sse_config)
    closed_events = []
    client.on("closed", lambda d: closed_events.append(d))

    client.close()

    assert len(closed_events) == 1

  def test_close_cleans_up_http_client(self, sse_config):
    """Test close closes the httpx client."""
    client = SSEClient(sse_config)
    mock_http = Mock()
    client.client = mock_http

    client.close()

    mock_http.close.assert_called_once()
    assert client.client is None

  def test_close_cleans_up_context_manager(self, sse_config):
    """Test close exits the stream context manager."""
    client = SSEClient(sse_config)
    mock_ctx = MagicMock()
    client._context_manager = mock_ctx

    client.close()

    mock_ctx.__exit__.assert_called_once_with(None, None, None)

  def test_is_connected(self, sse_config):
    """Test is_connected reflects state."""
    client = SSEClient(sse_config)
    assert client.is_connected() is False

    client.client = Mock()
    assert client.is_connected() is True

    client.closed = True
    assert client.is_connected() is False


# ── Listener error handling ──────────────────────────────────────────


@pytest.mark.unit
class TestListenerErrors:
  """Test that listener errors don't break other listeners."""

  def test_error_in_listener_doesnt_stop_others(self, sse_config):
    """Test that a failing listener doesn't prevent others from running."""
    client = SSEClient(sse_config)

    results = []
    client.on("test", lambda d: (_ for _ in ()).throw(ValueError("boom")))
    client.on("test", lambda d: results.append(d))

    client.emit("test", "data")

    assert results == ["data"]

  def test_emit_to_nonexistent_event_is_noop(self, sse_config):
    """Test emitting to an event with no listeners doesn't raise."""
    client = SSEClient(sse_config)
    client.emit("nonexistent", "data")  # Should not raise


def _sse(*events):
  """Encode (name, payload) pairs as a raw SSE body."""
  return b"".join(
    f"event: {name}\ndata: {json.dumps(data)}\n\n".encode() for name, data in events
  )


class _DroppingStream(httpx.SyncByteStream, httpx.AsyncByteStream):
  """Yields a body, then fails the way a dropped connection does."""

  def __init__(self, body):
    self.body = body

  def __iter__(self):
    yield self.body
    raise httpx.RemoteProtocolError("peer closed connection")

  async def __aiter__(self):
    yield self.body
    raise httpx.RemoteProtocolError("peer closed connection")


COMPLETED = _sse(("connected", {}), ("operation_completed", {"result": {"ok": True}}))


def _responses(*scripted):
  """A handler replaying scripted responses, recording each request."""
  remaining = list(scripted)
  seen = []

  def handler(request):
    seen.append(request)
    return remaining.pop(0) if len(remaining) > 1 else remaining[0]

  return handler, seen


@pytest.fixture
def fast_config():
  return SSEConfig(base_url="https://api.test", max_retries=3, retry_delay=1)


def _run_sync(config, handler):
  real_client = httpx.Client
  with patch(
    "robosystems_client.clients.sse_client.httpx.Client",
    side_effect=lambda **kw: real_client(transport=httpx.MockTransport(handler), **kw),
  ):
    client = SSEClient(config)
    events = {"completed": [], "errors": [], "exhausted": [], "reconnecting": []}
    client.on("operation_completed", events["completed"].append)
    client.on("error", events["errors"].append)
    client.on("max_retries_exceeded", events["exhausted"].append)
    client.on("reconnecting", events["reconnecting"].append)
    client.connect("op_1")
    return events


class TestStreamInterruption:
  """A broken stream says nothing about the operation behind it."""

  def test_a_dropped_stream_reconnects_and_reaches_the_result(self, fast_config):
    handler, seen = _responses(
      httpx.Response(200, stream=_DroppingStream(_sse(("operation_progress", {})))),
      httpx.Response(200, content=COMPLETED),
    )

    events = _run_sync(fast_config, handler)

    assert len(seen) == 2
    assert events["completed"] == [{"result": {"ok": True}}]
    assert events["errors"] == []

  def test_a_clean_close_before_the_end_reconnects(self, fast_config):
    handler, seen = _responses(
      httpx.Response(200, content=_sse(("operation_progress", {}))),
      httpx.Response(200, content=COMPLETED),
    )

    events = _run_sync(fast_config, handler)

    assert len(seen) == 2
    assert len(events["completed"]) == 1

  def test_a_503_while_reconnecting_is_retried(self, fast_config):
    handler, seen = _responses(
      httpx.Response(200, stream=_DroppingStream(_sse(("operation_progress", {})))),
      httpx.Response(503, content=b"unavailable"),
      httpx.Response(200, content=COMPLETED),
    )

    events = _run_sync(fast_config, handler)

    assert len(seen) == 3
    assert len(events["completed"]) == 1
    assert events["errors"] == []

  def test_a_refused_credential_is_not_retried(self, fast_config):
    handler, seen = _responses(httpx.Response(401, content=b"denied"))

    events = _run_sync(fast_config, handler)

    assert len(seen) == 1
    assert "401" in str(events["errors"][0])
    assert events["reconnecting"] == []

  def test_stream_end_stops_without_reconnecting(self, fast_config):
    body = _sse(("operation_awaiting_input", {}), ("stream_end", {"status": "paused"}))
    handler, seen = _responses(httpx.Response(200, content=body))

    events = _run_sync(fast_config, handler)

    assert len(seen) == 1
    assert events["reconnecting"] == []

  def test_the_servers_own_error_is_final(self, fast_config):
    """A stream the server answers with `event: error` is not reopened: every
    reconnect would get the same answer, and a caller with no timeout would
    never get a verdict."""
    body = _sse(("connected", {}), ("error", {"error": "Too many connections"}))
    handler, seen = _responses(httpx.Response(200, content=body))

    events = _run_sync(fast_config, handler)

    assert len(seen) == 1
    assert events["errors"] == [{"error": "Too many connections"}]
    assert events["reconnecting"] == []
    assert events["exhausted"] == []

  def test_the_servers_own_error_is_final_for_the_async_client(self, fast_config):
    body = _sse(("connected", {}), ("error", {"error": "Too many connections"}))
    handler, seen = _responses(httpx.Response(200, content=body))
    real_client = httpx.AsyncClient
    errors = []

    async def run():
      with patch(
        "robosystems_client.clients.sse_client.httpx.AsyncClient",
        side_effect=lambda **kw: real_client(
          transport=httpx.MockTransport(handler), **kw
        ),
      ):
        client = AsyncSSEClient(fast_config)
        client.on("error", errors.append)
        await client.connect("op_1")

    asyncio.run(run())

    assert len(seen) == 1
    assert errors == [{"error": "Too many connections"}]

  def test_reopening_without_progress_does_not_reset_the_budget(self, fast_config):
    handler, seen = _responses(
      httpx.Response(200, stream=_DroppingStream(_sse(("connected", {}))))
    )

    events = _run_sync(fast_config, handler)

    assert len(seen) == fast_config.max_retries + 1
    assert len(events["exhausted"]) == 1

  def test_progress_resets_the_budget(self, fast_config):
    dropping = [
      httpx.Response(200, stream=_DroppingStream(_sse(("operation_progress", {}))))
      for _ in range(fast_config.max_retries + 2)
    ]
    handler, seen = _responses(*dropping, httpx.Response(200, content=COMPLETED))

    events = _run_sync(fast_config, handler)

    assert len(seen) == fast_config.max_retries + 3
    assert events["exhausted"] == []
    assert len(events["completed"]) == 1

  def test_the_async_client_reconnects_too(self, fast_config):
    handler, seen = _responses(
      httpx.Response(200, stream=_DroppingStream(_sse(("operation_progress", {})))),
      httpx.Response(503, content=b"unavailable"),
      httpx.Response(200, content=COMPLETED),
    )
    real_client = httpx.AsyncClient
    completed = []

    async def run():
      with patch(
        "robosystems_client.clients.sse_client.httpx.AsyncClient",
        side_effect=lambda **kw: real_client(
          transport=httpx.MockTransport(handler), **kw
        ),
      ):
        client = AsyncSSEClient(fast_config)
        client.on("operation_completed", completed.append)
        await client.connect("op_1")

    asyncio.run(run())

    assert len(seen) == 3
    assert completed == [{"result": {"ok": True}}]
