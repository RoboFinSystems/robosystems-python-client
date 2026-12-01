"""Every REST call the facades make carries a timeout."""

import socket
import threading
import time
from unittest.mock import Mock, patch

import httpx
import pytest

from robosystems_client.clients.facade import RoboSystemsClientConfig
from robosystems_client.clients.operator_client import OperatorClient, OperatorOptions
from robosystems_client.clients.retry import (
  DEFAULT_TIMEOUT_SECONDS,
  retrying_authenticated_client,
  retrying_client,
)


@pytest.fixture
def stalled_server():
  """A server that accepts connections and never answers."""
  listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  listener.bind(("127.0.0.1", 0))
  listener.listen(8)
  held: list[socket.socket] = []
  stop = threading.Event()

  def accept():
    listener.settimeout(0.1)
    while not stop.is_set():
      try:
        conn, _ = listener.accept()
        held.append(conn)
      except OSError:
        continue

  thread = threading.Thread(target=accept, daemon=True)
  thread.start()
  yield f"http://127.0.0.1:{listener.getsockname()[1]}"
  stop.set()
  thread.join()
  for conn in held:
    conn.close()
  listener.close()


@pytest.mark.unit
class TestRestTimeouts:
  @pytest.mark.parametrize(
    "build",
    [
      lambda url, cfg: retrying_authenticated_client(
        base_url=url, token="rfs_test", config=cfg
      ),
      lambda url, cfg: retrying_client(
        base_url=url, headers={"X-API-Key": "rfs_test"}, config=cfg
      ),
    ],
    ids=["authenticated", "plain"],
  )
  def test_a_stalled_server_times_out(self, stalled_server, build):
    client = build(stalled_server, {"timeout": 0.5})
    started = time.monotonic()
    with pytest.raises(httpx.TimeoutException):
      client.get_httpx_client().get("/v1/status")
    assert time.monotonic() - started < 5

  def test_the_default_is_sixty_seconds(self):
    client = retrying_client(base_url="http://localhost", config={})
    assert client.get_httpx_client().timeout == httpx.Timeout(DEFAULT_TIMEOUT_SECONDS)

  def test_the_facade_default_matches(self):
    assert RoboSystemsClientConfig().timeout == DEFAULT_TIMEOUT_SECONDS


@pytest.mark.unit
class TestOperatorMaxWait:
  def test_a_queued_run_stops_waiting_at_max_wait(self):
    """With no stream verdict the run is polled, but only for `max_wait`."""
    operator = OperatorClient(
      {"base_url": "http://localhost:8000", "token": "rfs_test", "headers": {}}
    )
    running = Mock(status_code=200, parsed={"status": "running"})
    outcome: list = []

    def wait():
      try:
        operator._wait_for_operator_completion(
          "op-1", OperatorOptions(max_wait=1, poll_interval=0.05)
        )
      except Exception as error:
        outcome.append(error)

    with (
      patch("robosystems_client.clients.operator_client.SSEClient") as stream,
      patch(
        "robosystems_client.clients.operator_client.get_operation_status",
        return_value=running,
      ),
    ):
      stream.return_value.connect.return_value = None
      worker = threading.Thread(target=wait, daemon=True)
      worker.start()
      worker.join(timeout=5)

    assert not worker.is_alive(), "polling ignored max_wait"
    assert isinstance(outcome[0], TimeoutError)
    assert "still running after 1s" in str(outcome[0])
