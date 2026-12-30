"""What a Cypher query and an operator run owe their caller, over a real socket.

A result cut at the server's row cap says so; the time limit asked for is sent
and waited for; a lost stream is not a verdict; `max_wait` holds while a stream
is live. The sync and async clients are held to the same contract.
"""

import asyncio
import functools
import json
import threading
import time
import warnings
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest

from robosystems_client.clients import TruncatedResultWarning
from robosystems_client.clients.auth_integration import AuthenticatedClients
from robosystems_client.clients.operation_client import OperationOutcomeUnknownError
from robosystems_client.clients.operator_client import (
  OperatorClient,
  OperatorOptions,
  OperatorQueryRequest,
)
from robosystems_client.clients.query_client import (
  AsyncQueryClient,
  QueryClient,
  QueryOptions,
  QueryRequest,
)
from robosystems_client.clients.sse_client import SSEConfig

CYPHER = "MATCH (n) RETURN n.id AS n"
ROWS = [{"n": 1}, {"n": 2}]
PAYLOAD = {"data": ROWS, "columns": ["n"], "row_count": 2, "execution_time_ms": 5}
QUEUED = {"status": "queued", "operation_id": "op_1", "queue_position": 1}


def _frame(event, data):
  return f"event: {event}\ndata: {json.dumps(data)}\n\n".encode()


class _Server(ThreadingHTTPServer):
  daemon_threads = True
  answer = (200, "application/json", b"{}")
  # The operation stream: frames, then a close; or keepalives until told to stop.
  frames: list = []
  live = False
  delay = 0.0
  stream_status = 200
  status = {"operation_id": "op_1", "status": "running"}

  def __init__(self):
    super().__init__(("127.0.0.1", 0), _Handler)
    self.bodies: list = []
    self.status_checks = 0
    self.stopped = threading.Event()

  def inline(self, truncated):
    body = {"success": True, "graph_id": "kg1", "timestamp": "t", **PAYLOAD}
    self.answer = (200, "application/json", {**body, "truncated": truncated})

  def ndjson(self, truncated):
    lines = [
      {"columns": ["n"], "rows": ROWS},
      {"complete": True, "total_rows": 2, "truncated": truncated},
    ]
    body = "\n".join(json.dumps(line) for line in lines).encode()
    self.answer = (200, "application/x-ndjson", body)

  def queued(self, truncated=False):
    self.answer = (202, "application/json", QUEUED)
    result = {**PAYLOAD, "truncated": truncated}
    self.frames = [_frame("operation_completed", {"result": result})]


class _Handler(BaseHTTPRequestHandler):
  server: _Server

  def log_message(self, format, *args):
    pass

  def _reply(self, code, content_type, body):
    if not isinstance(body, bytes):
      body = json.dumps(body).encode()
    self.send_response(code)
    self.send_header("Content-Type", content_type)
    self.send_header("Content-Length", str(len(body)))
    self.end_headers()
    self.wfile.write(body)

  def do_POST(self):
    length = int(self.headers["Content-Length"])
    self.server.bodies.append(json.loads(self.rfile.read(length)))
    self.server.stopped.wait(self.server.delay)
    try:
      self._reply(*self.server.answer)
    except OSError:
      pass

  def do_GET(self):
    if self.path.endswith("/status"):
      self.server.status_checks += 1
      return self._reply(200, "application/json", self.server.status)
    if self.server.stream_status != 200:
      return self._reply(self.server.stream_status, "application/json", {})
    self.send_response(200)
    self.send_header("Content-Type", "text/event-stream")
    self.end_headers()
    try:
      # Sent once: a reconnect resumes after what it has already received.
      frames, self.server.frames = self.server.frames, []
      for frame in frames:
        self.wfile.write(frame)
      self.wfile.flush()
      while self.server.live and not self.server.stopped.wait(0.1):
        self.wfile.write(_frame("keepalive", {}))
        self.wfile.flush()
    except OSError:
      pass


@pytest.fixture
def server():
  instance = _Server()
  threading.Thread(target=instance.serve_forever, args=(0.01,), daemon=True).start()
  yield instance
  instance.stopped.set()
  instance.shutdown()
  instance.server_close()


@pytest.fixture
def config(server):
  return {
    "base_url": f"http://127.0.0.1:{server.server_port}",
    "token": "rfs_test",
    "headers": {"X-API-Key": "rfs_test"},
  }


@pytest.fixture(autouse=True)
def quick_reconnects(monkeypatch):
  monkeypatch.setattr(
    "robosystems_client.clients.query_client.SSEConfig",
    functools.partial(SSEConfig, retry_delay=1),
  )


def _sync_execute(config, request, options=None):
  result = QueryClient(config).execute_query("kg1", request, options)
  return result if hasattr(result, "data") else list(result)


def _async_execute(config, request, options=None):
  async def run():
    result = await AsyncQueryClient(config).execute_query("kg1", request, options)
    return result if hasattr(result, "data") else [row async for row in result]

  return asyncio.run(run())


def _sync_stream(config):
  return list(QueryClient(config).stream_query("kg1", CYPHER))


def _async_stream(config):
  async def run():
    return [row async for row in AsyncQueryClient(config).stream_query("kg1", CYPHER)]

  return asyncio.run(run())


BOTH = pytest.mark.parametrize(
  "execute", [_sync_execute, _async_execute], ids=["sync", "async"]
)
SHAPES = pytest.mark.parametrize("shape", ["inline", "ndjson", "queued"])


@pytest.mark.unit
class TestTruncated:
  @BOTH
  @SHAPES
  @pytest.mark.parametrize("truncated", [True, False])
  def test_a_result_carries_the_flag(self, server, config, execute, shape, truncated):
    getattr(server, shape)(truncated)
    result = execute(config, QueryRequest(query=CYPHER))
    assert result.data == ROWS
    assert result.truncated is truncated

  @SHAPES
  @pytest.mark.parametrize("truncated", [True, False])
  def test_the_authenticated_client_carries_the_flag(
    self, server, config, shape, truncated
  ):
    getattr(server, shape)(truncated)
    clients = AuthenticatedClients("rfs_test", base_url=config["base_url"])
    result = clients.execute_cypher_query("kg1", CYPHER)
    assert result["data"] == ROWS
    assert result["truncated"] is truncated

  @SHAPES
  @pytest.mark.parametrize("stream", [_sync_stream, _async_stream])
  def test_iterated_rows_end_with_a_warning(self, server, config, stream, shape):
    getattr(server, shape)(True)
    with pytest.warns(TruncatedResultWarning, match="after 2 rows"):
      assert stream(config) == ROWS

  @SHAPES
  @pytest.mark.parametrize("stream", [_sync_stream, _async_stream])
  def test_a_whole_result_does_not_warn(self, server, config, stream, shape):
    getattr(server, shape)(False)
    with warnings.catch_warnings():
      warnings.simplefilter("error", TruncatedResultWarning)
      assert stream(config) == ROWS

  def test_a_server_that_does_not_send_the_flag(self, server, config):
    server.answer = (200, "application/json", PAYLOAD)
    assert QueryClient(config).query("kg1", CYPHER).truncated is False


@pytest.mark.unit
class TestQueryTimeout:
  @BOTH
  def test_the_limit_is_sent(self, server, config, execute):
    server.inline(False)
    execute(config, QueryRequest(query=CYPHER, timeout=300))
    assert server.bodies[0]["timeout"] == 300

  @BOTH
  @pytest.mark.parametrize("asked, sent", [(301, 300), (600, 300), (0.5, 1), (0, 60)])
  def test_a_limit_the_server_would_refuse_is_kept_in_its_range(
    self, server, config, execute, asked, sent
  ):
    server.inline(False)
    execute(config, QueryRequest(query=CYPHER, timeout=asked))
    assert server.bodies[0]["timeout"] == sent

  @BOTH
  def test_unset_leaves_the_default(self, server, config, execute):
    server.inline(False)
    execute(config, QueryRequest(query=CYPHER))
    assert server.bodies[0]["timeout"] == 60

  @BOTH
  def test_a_longer_limit_is_waited_for(self, server, config, execute, monkeypatch):
    """The answer comes after the client's own timeout, but within the limit."""
    monkeypatch.setattr(
      "robosystems_client.clients.retry.READ_TIMEOUT_MARGIN_SECONDS", 2.0
    )
    config["timeout"] = 0.3
    server.inline(False)
    server.delay = 0.8

    with pytest.raises(Exception, match="timed out|ReadTimeout|execution failed"):
      execute(config, QueryRequest(query=CYPHER))
    assert execute(config, QueryRequest(query=CYPHER, timeout=1)).data == ROWS

  @pytest.mark.parametrize(
    "rest_timeout",
    [
      lambda c, limit: QueryClient(c)._rest_client(limit).get_httpx_client().timeout,
      lambda c, limit: (
        AsyncQueryClient(c)._rest_client(limit).get_async_httpx_client().timeout
      ),
    ],
    ids=["sync", "async"],
  )
  def test_the_read_outlasts_the_limit(self, config, rest_timeout):
    long = rest_timeout(config, 300)
    assert long.read > 300
    assert long.connect == 60
    assert rest_timeout(config, 5).read == 60
    assert rest_timeout(config, None) == httpx.Timeout(60)


@pytest.mark.unit
class TestLostStream:
  """The query runs on without its stream, so `/status` gives the verdict."""

  @BOTH
  @pytest.mark.parametrize("mode", ["auto", "stream"])
  @pytest.mark.parametrize("stream_status", [200, 401, 503])
  def test_the_result_is_still_returned(
    self, server, config, execute, mode, stream_status
  ):
    server.queued()
    server.stream_status = stream_status
    server.frames = [_frame("data_chunk", {"rows": ROWS[:1]})]
    server.status = {"status": "completed", "result": {**PAYLOAD, "truncated": True}}

    with warnings.catch_warnings():
      warnings.simplefilter("ignore", TruncatedResultWarning)
      result = execute(config, QueryRequest(query=CYPHER), QueryOptions(mode=mode))

    if mode == "stream":
      assert result == ROWS
    else:
      assert result.data == ROWS
      assert result.truncated is True

  @BOTH
  @pytest.mark.parametrize("mode", ["auto", "stream"])
  @pytest.mark.parametrize(
    ("status", "message"),
    [
      ({"status": "failed", "error": "Binder exception"}, "Binder exception"),
      ({"status": "cancelled"}, "cancelled"),
    ],
  )
  def test_a_failure_is_the_querys_own(
    self, server, config, execute, mode, status, message
  ):
    server.queued()
    server.frames = []
    server.status = status
    with pytest.raises(Exception, match=message):
      execute(config, QueryRequest(query=CYPHER), QueryOptions(mode=mode))

  @BOTH
  @pytest.mark.parametrize("mode", ["auto", "stream"])
  @pytest.mark.parametrize(
    ("event", "message"),
    [("operation_error", "Binder exception"), ("operation_cancelled", "cancelled")],
  )
  def test_a_terminal_event_needs_no_status_check(
    self, server, config, execute, mode, event, message
  ):
    server.queued()
    server.frames = [_frame(event, {"error": "Binder exception"})]
    with pytest.raises(Exception, match=message):
      execute(config, QueryRequest(query=CYPHER), QueryOptions(mode=mode))
    assert server.status_checks == 0

  @BOTH
  def test_a_stream_ended_by_the_server_without_a_result(self, server, config, execute):
    server.queued()
    server.frames = [_frame("stream_end", {"status": "completed"})]
    server.status = {"status": "completed", "result": PAYLOAD}
    assert execute(config, QueryRequest(query=CYPHER)).data == ROWS

  @BOTH
  def test_a_result_without_a_row_count_counts_its_rows(self, server, config, execute):
    server.queued()
    server.frames = [_frame("operation_completed", {"result": {"data": ROWS}})]
    assert execute(config, QueryRequest(query=CYPHER)).row_count == 2

  def test_closing_the_client_ends_the_wait(self, server, config):
    server.queued()
    server.frames = [_frame("operation_progress", {"message": "working"})]
    server.live = True
    client = QueryClient(config)
    options = QueryOptions(mode="stream", on_progress=lambda _message: client.close())
    with pytest.raises(OperationOutcomeUnknownError, match="ended before a result"):
      list(client.execute_query("kg1", QueryRequest(query=CYPHER), options))
    assert server.status_checks == 0


@pytest.mark.unit
class TestOperatorMaxWait:
  def _run(self, config, options):
    outcome = {}

    def wait():
      try:
        outcome["result"] = OperatorClient(config).execute_query(
          "kg1", OperatorQueryRequest(message="hi"), options
        )
      except Exception as error:
        outcome["error"] = error

    worker = threading.Thread(target=wait, daemon=True)
    started = time.monotonic()
    worker.start()
    worker.join(timeout=5)
    assert not worker.is_alive(), "still waiting past max_wait"
    return outcome, time.monotonic() - started

  def test_it_bounds_a_live_stream(self, server, config):
    server.queued()
    server.frames = []
    server.live = True
    outcome, elapsed = self._run(config, OperatorOptions(max_wait=1))
    assert isinstance(outcome["error"], TimeoutError)
    assert "still running after 1s" in str(outcome["error"])
    assert elapsed >= 1

  def test_a_result_in_time_is_returned_at_once(self, server, config):
    server.queued()
    server.frames = [_frame("operation_completed", {"result": {"content": "hello"}})]
    server.live = True
    outcome, elapsed = self._run(config, OperatorOptions(max_wait=30))
    assert outcome["result"].content == "hello"
    assert elapsed < 4

  def test_a_failure_in_time_is_raised(self, server, config):
    server.queued()
    server.frames = [_frame("operation_error", {"message": "no credits"})]
    outcome, _ = self._run(config, OperatorOptions(max_wait=30))
    assert "no credits" in str(outcome["error"])

  def test_a_lost_stream_is_polled_within_the_wait(self, server, config):
    server.queued()
    server.frames = []
    server.status = {"status": "completed", "result": {"content": "hello"}}
    outcome, _ = self._run(config, OperatorOptions(max_wait=30))
    assert outcome["result"].content == "hello"
