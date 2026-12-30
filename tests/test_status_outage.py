"""A gap in contact with `/status` is not an outcome.

Every wait that has moved on to `/status` keeps asking until it has failed for
a minute, over at least three tries. Only a definite refusal ends it sooner.
The caller's own limit, a cancel and a close still win. The clock is fake.
"""

import asyncio
import threading
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from robosystems_client.clients import OperationOutcomeUnknownError
from robosystems_client.clients.operation_client import (
  AsyncOperationClient,
  MonitorOptions,
  OperationClient,
  OperationStatus,
)
from robosystems_client.clients.operator_client import OperatorClient, OperatorOptions
from robosystems_client.clients.query_client import (
  AsyncQueryClient,
  QueryClient,
  QueryOptions,
)

DOWN = ConnectionError("network down")
RUNNING = (200, {"status": "running"})
DONE = (200, {"status": "completed", "result": {"content": "ok", "data": [{"n": 1}]}})


def _client(cls, config):
  return cls({**config, "token": "rfs_test"})


def _monitor(config, limit=None, client=None):
  client = client or _client(OperationClient, config)
  return client.monitor_operation("op_1", MonitorOptions(timeout=limit)).result


def _async_monitor(config, limit=None, client=None):
  client = client or _client(AsyncOperationClient, config)
  options = MonitorOptions(timeout=limit)
  return asyncio.run(client.monitor_operation("op_1", options)).result


def _query(config, limit=None, client=None):
  client = client or _client(QueryClient, config)
  return client._wait_for_query_completion("op_1", QueryOptions())


def _async_query(config, limit=None, client=None):
  client = client or _client(AsyncQueryClient, config)
  return asyncio.run(client._wait_for_query_completion("op_1", QueryOptions()))


def _operator(config, limit=None, client=None):
  client = client or _client(OperatorClient, config)
  response = SimpleNamespace(status_code=202, parsed={"operation_id": "op_1"})
  return client._settle(response, OperatorOptions(max_wait=limit))


WAITS = {
  "monitor": _monitor,
  "async monitor": _async_monitor,
  "query": _query,
  "async query": _async_query,
  "operator": _operator,
}
EVERY = pytest.mark.parametrize("wait", WAITS.values(), ids=WAITS.keys())
LIMITED = pytest.mark.parametrize(
  "wait", [_monitor, _async_monitor, _operator], ids=["sync", "async", "operator"]
)


@pytest.fixture
def status(clock):
  """The `/status` answers, given by the time since the stream was lost."""
  server = SimpleNamespace(answer=lambda elapsed: RUNNING, asked=[])

  def ask(**_kwargs):
    server.asked.append(clock.elapsed)
    assert len(server.asked) < 200, "still asking"
    answer = server.answer(clock.elapsed)
    if isinstance(answer, Exception):
      raise answer
    code, body = answer
    return SimpleNamespace(status_code=code, parsed=body, content=b"")

  async def ask_async(**kwargs):
    return ask(**kwargs)

  stream = MagicMock(closed=False)
  async_stream = MagicMock(closed=False, connect=AsyncMock(), close=AsyncMock())
  api = "robosystems_client.api.operations.get_operation_status"
  clients = "robosystems_client.clients"
  with (
    patch(f"{api}.sync_detailed", ask),
    patch(f"{api}.asyncio_detailed", ask_async),
    patch(f"{clients}.operator_client.get_operation_status", ask),
    patch(f"{clients}.operation_client.SSEClient", return_value=stream),
    patch(f"{clients}.query_client.SSEClient", return_value=stream),
    patch(f"{clients}.operator_client.SSEClient", return_value=stream),
    patch(f"{clients}.operation_client.AsyncSSEClient", return_value=async_stream),
    patch(f"{clients}.query_client.AsyncSSEClient", return_value=async_stream),
  ):
    yield server


@pytest.mark.unit
class TestOutage:
  @EVERY
  @pytest.mark.parametrize(
    "failure",
    [
      DOWN,
      (503, None),
      (408, None),
      (429, {"detail": "slow down"}),
      (200, {}),
      (200, None),
    ],
    ids=["network", "503", "408", "429", "no status", "no body"],
  )
  def test_a_gap_under_a_minute_is_ridden_out(self, status, mock_config, wait, failure):
    status.answer = lambda elapsed: failure if elapsed < 50 else DONE
    assert wait(mock_config) is not None
    assert status.asked[-1] >= 50

  @EVERY
  @pytest.mark.parametrize("failure", [DOWN, (503, None), (200, {})])
  def test_a_minute_without_an_answer_ends_the_wait(
    self, status, mock_config, wait, failure
  ):
    status.answer = lambda elapsed: failure
    with pytest.raises(OperationOutcomeUnknownError):
      wait(mock_config)
    assert 60 <= status.asked[-1] < 65

  @EVERY
  def test_any_answer_starts_the_minute_again(self, status, mock_config, wait):
    status.answer = lambda elapsed: (
      DONE if elapsed > 150 else RUNNING if 48 <= elapsed < 52 else DOWN
    )
    with pytest.raises(OperationOutcomeUnknownError):
      wait(mock_config)
    assert 108 <= status.asked[-1] < 118

  @EVERY
  def test_a_clock_that_jumps_still_gets_three_tries(
    self, status, mock_config, wait, clock
  ):
    """A machine that slept through the first check asks again when it wakes."""

    def answer(elapsed):
      if len(status.asked) == 1:
        clock.now += 3600
      return DOWN if len(status.asked) < 3 else DONE

    status.answer = answer
    assert wait(mock_config) is not None
    assert len(status.asked) == 3

  @EVERY
  @pytest.mark.parametrize("code", [401, 403, 404])
  def test_a_refusal_ends_the_wait_at_once(self, status, mock_config, wait, code):
    status.answer = lambda elapsed: (code, {"detail": "no such operation"})
    with pytest.raises(OperationOutcomeUnknownError, match=str(code)):
      wait(mock_config)
    assert len(status.asked) == 1


@pytest.mark.unit
class TestTheCallerWins:
  @LIMITED
  def test_a_limit_inside_an_outage(self, status, mock_config, wait):
    status.answer = lambda elapsed: DOWN
    with pytest.raises(TimeoutError):
      wait(mock_config, limit=10)
    assert status.asked[-1] <= 10

  @pytest.mark.parametrize(
    ("cls", "wait"),
    [(QueryClient, _query), (OperatorClient, _operator)],
    ids=["query", "operator"],
  )
  def test_a_close(self, status, mock_config, wait, cls):
    client = _client(cls, mock_config)

    def answer(elapsed):
      if elapsed >= 10:
        client.close()
      return DOWN

    status.answer = answer
    with pytest.raises(OperationOutcomeUnknownError, match="closed"):
      wait(mock_config, client=client)
    assert status.asked[-1] == 10
    assert not client._waits

  @pytest.mark.parametrize("close", ["close_all", "close_operation"])
  def test_closing_a_monitor(self, status, mock_config, close):
    client = _client(OperationClient, mock_config)
    # The lock that guards the monitors is not held while a check is made.
    stop = client.close_all if close == "close_all" else None

    def answer(elapsed):
      stop() if stop else client.close_operation("op_1")
      return DOWN

    status.answer = answer
    with pytest.raises(OperationOutcomeUnknownError, match="closed"):
      _monitor(mock_config, client=client)
    assert len(status.asked) == 1
    assert not client._waits

  @pytest.mark.parametrize("close", ["close_all", "close_operation"])
  def test_closing_an_async_monitor(self, status, mock_config, close):
    client = _client(AsyncOperationClient, mock_config)
    status.answer = lambda elapsed: DOWN

    async def run():
      ask = client.get_operation_status

      async def ask_then_close(operation_id):
        await (
          client.close_all()
          if close == "close_all"
          else client.close_operation(operation_id)
        )
        return await ask(operation_id)

      with patch.object(client, "get_operation_status", ask_then_close):
        await client.monitor_operation("op_1")

    with pytest.raises(OperationOutcomeUnknownError, match="closed"):
      asyncio.run(run())
    assert len(status.asked) == 1

  @pytest.mark.parametrize("landed", [True, False])
  @pytest.mark.parametrize("is_async", [False, True], ids=["sync", "async"])
  def test_a_cancel(self, status, mock_config, is_async, landed):
    """One that landed settles the wait; one the API refused leaves it going."""
    client = _client(AsyncOperationClient if is_async else OperationClient, mock_config)
    code, state = (200, "cancelled") if landed else (409, None)
    answer = SimpleNamespace(status_code=code, parsed={"status": state})
    api = "robosystems_client.api.operations.cancel_operation"
    ask = client.get_operation_status

    def check(operation_id):
      if not status.asked:
        assert client.cancel_operation(operation_id) is landed
      return ask(operation_id)

    async def check_async(operation_id):
      if not status.asked:
        assert await client.cancel_operation(operation_id) is landed
      return await ask(operation_id)

    status.answer = lambda elapsed: DOWN if elapsed < 6 else DONE
    with (
      patch(f"{api}.sync_detailed", return_value=answer),
      patch(f"{api}.asyncio_detailed", AsyncMock(return_value=answer)),
      patch.object(client, "get_operation_status", check_async if is_async else check),
    ):
      outcome = client.monitor_operation("op_1")
      result = asyncio.run(outcome) if is_async else outcome

    expected = OperationStatus.CANCELLED if landed else OperationStatus.COMPLETED
    assert result.status is expected
    assert len(status.asked) == (1 if landed else 4)


@pytest.mark.unit
@pytest.mark.parametrize("wait", [_monitor, _operator], ids=["monitor", "operator"])
def test_a_status_call_that_hangs_does_not_outlast_the_limit(mock_config, wait):
  """Real time, a fifth of a second: the call itself never returns."""
  release = threading.Event()

  def hang(**_kwargs):
    release.wait(10)
    return SimpleNamespace(status_code=200, parsed={"status": "completed"})

  clients = "robosystems_client.clients"
  started = time.monotonic()
  try:
    with (
      patch(f"{clients}.operation_client.SSEClient"),
      patch(f"{clients}.operator_client.SSEClient"),
      patch(f"{clients}.operator_client.get_operation_status", hang),
      patch(
        "robosystems_client.api.operations.get_operation_status.sync_detailed", hang
      ),
      pytest.raises(TimeoutError),
    ):
      wait(mock_config, limit=0.2)
    assert time.monotonic() - started < 5
  finally:
    release.set()
