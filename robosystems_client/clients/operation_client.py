"""Operation Client for monitoring long-running operations

Provides comprehensive operation monitoring with SSE support.
"""

import asyncio
import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Callable, List, Set, TypeVar, cast
from datetime import datetime
from enum import Enum

from ..client import AuthenticatedClient, Client
from .retry import as_authenticated, request_timeout
from .sse_client import SSEClient, AsyncSSEClient, SSEConfig, EventType
from .token_utils import resolve_auth_headers

logger = logging.getLogger(__name__)

_T = TypeVar("_T")


class OperationStatus(Enum):
  """Standard operation statuses"""

  PENDING = "pending"
  QUEUED = "queued"
  RUNNING = "running"
  COMPLETED = "completed"
  FAILED = "failed"
  CANCELLED = "cancelled"


@dataclass
class OperationProgress:
  """Progress information for an operation"""

  message: str
  percentage: Optional[float] = None
  current_step: Optional[int] = None
  total_steps: Optional[int] = None
  timestamp: Optional[datetime] = None

  def __post_init__(self):
    if self.timestamp is None:
      self.timestamp = datetime.now()


@dataclass
class OperationResult:
  """Result from an operation"""

  operation_id: str
  status: OperationStatus
  result: Optional[Any] = None
  error: Optional[str] = None
  progress: List[OperationProgress] = field(default_factory=list)
  started_at: Optional[datetime] = None
  completed_at: Optional[datetime] = None
  execution_time_ms: Optional[int] = None

  def __post_init__(self):
    if self.progress is None:
      self.progress = []


@dataclass
class MonitorOptions:
  """Options for operation monitoring"""

  on_progress: Optional[Callable[[OperationProgress], None]] = None
  on_queue_update: Optional[Callable[[int, int], None]] = None
  timeout: Optional[float] = None  # seconds
  poll_interval: Optional[int] = None


def _parsed_dict(parsed: Any) -> Dict[str, Any] | None:
  """Body of a generated operations response as a plain dict.

  The operations endpoints are declared as free-form objects, so the
  generator emits models whose only field is ``additional_properties``
  — attribute access on them raises, whatever the payload contained.
  ``to_dict()`` is the accessor that works, and is what
  ``operator_client._poll_for_completion`` already uses.
  """
  if parsed is None:
    return None
  if hasattr(parsed, "to_dict"):
    return cast(Dict[str, Any], parsed.to_dict())
  if isinstance(parsed, dict):
    return cast(Dict[str, Any], parsed)
  return None


def _progress_percent(data: Dict[str, Any]) -> Optional[float]:
  """Progress of an `operation_progress` event; the API emits `progress_percent`."""
  percent = data.get("progress_percent")
  return percent if percent is not None else data.get("percentage")


def _status_result(operation_id: str, response: Any) -> Dict[str, Any]:
  """A ``/status`` response as a dict. An error answer carries ``http_status``."""
  payload = _parsed_dict(response.parsed)
  code = getattr(response, "status_code", None)
  if isinstance(code, int) and code >= 400:
    detail = (payload or {}).get("detail") or "no detail"
    return {
      "operation_id": operation_id,
      "status": "unknown",
      "error": f"{int(code)}: {detail}",
      "http_status": int(code),
    }
  if payload is None:
    return {"operation_id": operation_id, "status": "unknown"}
  return {
    "operation_id": operation_id,
    "status": payload.get("status", "unknown"),
    "progress": payload.get("progress"),
    "result": payload.get("result"),
    "error": payload.get("error"),
  }


DEFAULT_STATUS_POLL_SECONDS = 2.0

# `/status` has to keep failing for this long, over at least this many tries,
# before the outcome counts as unknown: a network gap must not lose an operation
# that is still going, and a machine that slept must get to ask again.
MAX_STATUS_FAILURE_SECONDS = 60.0
MIN_STATUS_FAILURES = 3

_TERMINAL_STATES = {
  "completed": OperationStatus.COMPLETED,
  "failed": OperationStatus.FAILED,
  "cancelled": OperationStatus.CANCELLED,
}


class OperationOutcomeUnknownError(Exception):
  """Neither the stream nor ``/status`` gave the outcome; the operation may
  still be running."""


class StatusOutage:
  """How long ``/status`` has gone without one readable answer."""

  def __init__(self) -> None:
    self._failures = 0
    self._since = 0.0

  def answered(self) -> None:
    self._failures = 0

  def failed(self, asked_at: float) -> bool:
    """Count a failed check; True once the outage has lasted long enough."""
    if self._failures == 0:
      self._since = asked_at
    self._failures += 1
    return (
      self._failures >= MIN_STATUS_FAILURES
      and time.monotonic() - self._since >= MAX_STATUS_FAILURE_SECONDS
    )


def is_definite_refusal(http_status: Any) -> bool:
  """A 4xx (expired, not ours, unauthenticated) that asking again won't change."""
  return (
    isinstance(http_status, int)
    and 400 <= http_status < 500
    and http_status not in (408, 429)
  )


@dataclass(eq=False)
class Wait:
  """One wait for an outcome, which the caller can stop between checks."""

  stopped: bool = False
  cancelled: bool = False

  def stop(self, cancelled: bool = False) -> None:
    self.cancelled = self.cancelled or cancelled
    self.stopped = True

  def ends(self, result: OperationResult) -> bool:
    """Whether a cancel settled ``result``; raises if the wait was closed."""
    if self.cancelled:
      result.status = OperationStatus.CANCELLED
      result.completed_at = datetime.now()
      return True
    if self.stopped:
      raise closed_error(result.operation_id)
    return False


def closed_error(operation_id: str) -> OperationOutcomeUnknownError:
  return OperationOutcomeUnknownError(
    f"The wait for operation {operation_id} was closed before a result"
  )


def run_until(
  deadline: Optional[float], work: Callable[[], _T], expired: Callable[[], Exception]
) -> _T:
  """``work()``, or ``expired()`` raised at the deadline, even if a call hangs."""
  if deadline is None:
    return work()
  done = threading.Event()
  value: List[_T] = []
  errors: List[Exception] = []

  def run() -> None:
    try:
      value.append(work())
    except Exception as error:
      errors.append(error)
    finally:
      done.set()

  threading.Thread(target=run, daemon=True).start()
  if not done.wait(max(0.0, deadline - time.monotonic())):
    raise expired()
  if errors:
    raise errors[0]
  return value[0]


def _settle_from_status(result: OperationResult, status: Dict[str, Any]) -> bool:
  """Fill ``result`` from a ``/status`` answer; True when it is terminal."""
  state = _TERMINAL_STATES.get(str(status.get("status")))
  if state is None:
    return False
  result.status = state
  result.result = status.get("result")
  error = status.get("error")
  result.error = str(error) if state is OperationStatus.FAILED and error else None
  result.completed_at = datetime.now()
  return True


def _raise_if_awaiting_input(operation_id: str, status: Dict[str, Any]) -> None:
  """An operation waiting on a person will not settle by being polled."""
  if status.get("status") == "awaiting_input":
    raise OperationOutcomeUnknownError(
      f"Operation {operation_id} stream ended before a terminal event: "
      "the operation is awaiting input"
    )


def _status_failure(status: Dict[str, Any]) -> bool:
  """Whether a ``/status`` answer is a failed check rather than a state."""
  return status.get("status") in ("error", "unknown")


def _no_verdict_error(
  operation_id: str, stream_error: Any, status: Dict[str, Any]
) -> Exception:
  return OperationOutcomeUnknownError(
    f"Operation {operation_id} stream ended before a terminal event "
    f"({stream_error or 'no terminal event'}); status check failed: "
    f"{status.get('error') or status.get('status')}"
  )


def _timed_out(operation_id: str, options: "MonitorOptions") -> TimeoutError:
  return TimeoutError(f"Operation {operation_id} timed out after {options.timeout}s")


def _next_poll_delay(
  operation_id: str, options: "MonitorOptions", deadline: Optional[float]
) -> float:
  """Seconds until the next ``/status`` poll, raising once the deadline passed."""
  delay = float(options.poll_interval or DEFAULT_STATUS_POLL_SECONDS)
  if deadline is None:
    return delay
  remaining = deadline - time.monotonic()
  if remaining <= 0:
    raise _timed_out(operation_id, options)
  return min(delay, remaining)


def _is_cancelled(response: Any, payload: Dict[str, Any] | None) -> bool:
  """Whether a `DELETE /v1/operations/{id}` answer reports the cancel landed.

  The API answers 200 with ``{operation_id, status: "cancelled", message}``.
  """
  code = getattr(response, "status_code", None)
  if isinstance(code, int) and code != 200:
    return False
  return payload is not None and payload.get("status") == "cancelled"


def _stop_waits(waits: Optional[Set[Wait]], cancelled: bool = False) -> None:
  for wait in waits or ():
    wait.stop(cancelled)


def _forget(waits: Dict[str, Set[Wait]], operation_id: str, wait: Wait) -> None:
  remaining = waits.get(operation_id, set())
  remaining.discard(wait)
  if not remaining:
    waits.pop(operation_id, None)


class OperationClient:
  """Client for monitoring operations via SSE"""

  def __init__(self, config: Dict[str, Any]):
    self.config = config
    self.base_url = config["base_url"]
    self.headers = dict(config.get("headers") or {})
    # Get token from config if passed by parent
    self.token = config.get("token")
    # Propagate the API key into SSE headers — SSE requests bypass the
    # AuthenticatedClient used by the generated REST methods, so the token
    # must be injected explicitly or the /stream endpoint returns 401.
    if self.token and "X-API-Key" not in self.headers:
      self.headers["X-API-Key"] = self.token
    self.active_operations: Dict[str, SSEClient] = {}
    self._waits: Dict[str, Set[Wait]] = {}
    # Thread safety for operations tracking
    self._lock = threading.Lock()

  def monitor_operation(
    self, operation_id: str, options: Optional[MonitorOptions] = None
  ) -> OperationResult:
    """Monitor a single operation until completion

    The SSE stream will replay all events from the beginning (from_sequence=0),
    so even if the operation completed before we connected, we'll still receive
    all events including the completion event.
    """
    if options is None:
      options = MonitorOptions()

    result = OperationResult(operation_id=operation_id, status=OperationStatus.PENDING)
    completed = False
    error = None
    stream_error: Any = None
    deadline = time.monotonic() + options.timeout if options.timeout else None
    # Set by a terminal event, or when the stream ends without one.
    settled = threading.Event()
    wait = Wait()

    # Set up SSE connection with event replay from the beginning
    # This handles the race condition where the operation may have already completed.
    # Headers are resolved per connect so a rotated JWT reaches the stream.
    sse_config = SSEConfig(
      base_url=self.base_url, headers=resolve_auth_headers(self.config)
    )
    sse_client = SSEClient(sse_config)

    def on_operation_started(data):
      result.status = OperationStatus.RUNNING
      result.started_at = datetime.now()

    def on_operation_progress(data):
      progress = OperationProgress(
        message=data.get("message", "Processing..."),
        percentage=_progress_percent(data),
        current_step=data.get("current_step"),
        total_steps=data.get("total_steps"),
      )
      result.progress.append(progress)

      if options.on_progress:
        options.on_progress(progress)

    def on_queue_update(data):
      result.status = OperationStatus.QUEUED
      if options.on_queue_update:
        options.on_queue_update(
          data.get("position", 0), data.get("estimated_wait_seconds", 0)
        )

    def on_operation_completed(data):
      nonlocal completed
      result.status = OperationStatus.COMPLETED
      result.result = data.get("result")
      result.completed_at = datetime.now()
      result.execution_time_ms = data.get("execution_time_ms")
      completed = True
      settled.set()

    def on_operation_error(err):
      nonlocal completed, error
      result.status = OperationStatus.FAILED
      result.error = err.get("message", err.get("error", "Unknown error"))
      result.completed_at = datetime.now()
      error = Exception(result.error)
      completed = True
      settled.set()

    def on_operation_cancelled(_data=None):
      nonlocal completed
      result.status = OperationStatus.CANCELLED
      result.completed_at = datetime.now()
      completed = True
      settled.set()

    def on_connection_error(err):
      # The stream failed, not the operation: `/status` gives the verdict.
      nonlocal stream_error
      stream_error = err
      settled.set()

    # Register event handlers
    sse_client.on(EventType.OPERATION_STARTED.value, on_operation_started)
    sse_client.on(EventType.OPERATION_PROGRESS.value, on_operation_progress)
    sse_client.on(EventType.QUEUE_UPDATE.value, on_queue_update)
    sse_client.on(EventType.OPERATION_COMPLETED.value, on_operation_completed)
    sse_client.on(EventType.OPERATION_ERROR.value, on_operation_error)
    sse_client.on(EventType.OPERATION_CANCELLED.value, on_operation_cancelled)
    # Surface transport-level errors (bad status, dropped connection,
    # max retries exceeded) so the wait loop terminates instead of hanging.
    sse_client.on("error", on_connection_error)
    sse_client.on("max_retries_exceeded", on_connection_error)

    def read_stream():
      try:
        sse_client.connect(operation_id)
      finally:
        settled.set()

    # Connect and monitor. Registered first so cancel_operation() can close
    # the stream.
    try:
      with self._lock:
        self.active_operations[operation_id] = sse_client
        self._waits.setdefault(operation_id, set()).add(wait)
      if options.timeout:
        # connect() blocks on the socket, and closing the stream from another
        # thread does not wake that read, so the stream is read on a worker
        # and the timeout is kept here.
        threading.Thread(target=read_stream, daemon=True).start()
        if not settled.wait(options.timeout):
          raise TimeoutError(
            f"Operation {operation_id} timed out after {options.timeout}s"
          )
      else:
        read_stream()

      if not completed:
        # The stream ended without a verdict (dropped, refused, out of
        # retries); the operation runs on regardless, so `/status` decides.
        run_until(
          deadline,
          lambda: self._follow_status(
            operation_id, result, options, deadline, stream_error, wait
          ),
          lambda: _timed_out(operation_id, options),
        )

    finally:
      # Clean up with thread safety
      with self._lock:
        _forget(self._waits, operation_id, wait)
        if operation_id in self.active_operations:
          self.active_operations[operation_id].close()
          del self.active_operations[operation_id]

    return result

  def _follow_status(
    self,
    operation_id: str,
    result: OperationResult,
    options: MonitorOptions,
    deadline: Optional[float],
    stream_error: Any,
    wait: Optional[Wait] = None,
  ) -> None:
    """Poll ``/status`` until the operation settles, the deadline passes, the
    caller stops the wait, or the check is refused or fails for too long."""
    outage = StatusOutage()
    wait = wait or Wait()
    while not wait.ends(result):
      asked_at = time.monotonic()
      status = self.get_operation_status(operation_id)
      if _settle_from_status(result, status):
        return
      _raise_if_awaiting_input(operation_id, status)
      if not _status_failure(status):
        outage.answered()
      elif is_definite_refusal(status.get("http_status")) or outage.failed(asked_at):
        raise _no_verdict_error(operation_id, stream_error, status)
      time.sleep(_next_poll_delay(operation_id, options, deadline))

  def get_operation_status(self, operation_id: str) -> Dict[str, Any]:
    """Get current status of an operation (sync API call)"""
    # This would use the generated SDK to call /v1/operations/{operation_id}/status
    from ..api.operations.get_operation_status import (
      sync_detailed as get_operation_status,
    )
    from .retry import as_authenticated, retrying_client

    # Plain Client with the headers current now (`token_provider` wins).
    client = retrying_client(
      base_url=self.base_url,
      headers=resolve_auth_headers(self.config),
      config=self.config,
    )
    try:
      # Auth travels in self.headers (X-API-Key / Authorization). The generated
      # function takes no `token` kwarg — passing one raised TypeError, which
      # the handler below laundered into a fake {"status": "error"} result, so
      # this call never succeeded whenever a token was configured.
      #
      # Read through `to_dict()`, not attributes: the second incarnation of
      # that same bug was `response.parsed.status` raising AttributeError on
      # an additional-properties model, laundered into the same fake result
      # for *every* response — including successful ones.
      response = get_operation_status(
        operation_id=operation_id, client=as_authenticated(client)
      )
      return _status_result(operation_id, response)
    except Exception as e:
      # Logged rather than silently shaped into a result: swallowing here is
      # what hid the TypeError above for as long as it lived.
      logger.warning("Failed to get status for operation %s: %s", operation_id, e)
      return {"operation_id": operation_id, "status": "error", "error": str(e)}

  def cancel_operation(self, operation_id: str) -> bool:
    """Cancel an operation"""
    # This would use the generated SDK to call /v1/operations/{operation_id}/cancel
    from ..api.operations.cancel_operation import sync_detailed as cancel_operation
    from .retry import as_authenticated, retrying_client

    # Plain Client with the headers current now (`token_provider` wins).
    client = retrying_client(
      base_url=self.base_url,
      headers=resolve_auth_headers(self.config),
      config=self.config,
    )
    try:
      # See get_operation_status: no `token` kwarg, and the body is read
      # through `to_dict()` because attribute access always raises.
      response = cancel_operation(
        operation_id=operation_id, client=as_authenticated(client)
      )
      payload = _parsed_dict(response.parsed)
      cancelled = _is_cancelled(response, payload)
    except Exception as e:
      logger.warning("Failed to cancel operation %s: %s", operation_id, e)
      return False

    # Close any active SSE connection with thread safety. This used to sit
    # after an early `return` on the success path, so the one case that
    # needs it — the cancel actually landed — was the one case that skipped
    # it, leaking the stream.
    with self._lock:
      if cancelled:
        _stop_waits(self._waits.get(operation_id), cancelled)
      if operation_id in self.active_operations:
        self.active_operations[operation_id].close()
        del self.active_operations[operation_id]

    return cancelled

  def list_operations(self) -> List[Dict[str, Any]]:
    """List all operations (if supported by the API)"""
    # This would be implemented if the API supports listing operations
    return []

  def close_all(self):
    """Close all active operation monitors"""
    with self._lock:
      for waits in self._waits.values():
        _stop_waits(waits)
      for sse_client in self.active_operations.values():
        sse_client.close()
      self.active_operations.clear()

  def close_operation(self, operation_id: str):
    """Close monitoring for a specific operation"""
    with self._lock:
      _stop_waits(self._waits.get(operation_id))
      if operation_id in self.active_operations:
        self.active_operations[operation_id].close()
        del self.active_operations[operation_id]


class AsyncOperationClient:
  """Async version of the operation client"""

  def __init__(self, config: Dict[str, Any]):
    self.config = config
    self.base_url = config["base_url"]
    self.headers = dict(config.get("headers") or {})
    self.token = config.get("token")
    if self.token and "X-API-Key" not in self.headers:
      self.headers["X-API-Key"] = self.token
    self.active_operations: Dict[str, AsyncSSEClient] = {}
    self._waits: Dict[str, Set[Wait]] = {}

  async def monitor_operation(
    self, operation_id: str, options: Optional[MonitorOptions] = None
  ) -> OperationResult:
    """Monitor a single operation until completion (async)"""
    if options is None:
      options = MonitorOptions()

    result = OperationResult(operation_id=operation_id, status=OperationStatus.PENDING)
    completed = False
    error = None
    stream_error: Any = None
    deadline = time.monotonic() + options.timeout if options.timeout else None
    wait = Wait()

    # Set up SSE connection; headers resolved per connect so a rotated JWT
    # reaches the stream.
    sse_config = SSEConfig(
      base_url=self.base_url, headers=resolve_auth_headers(self.config)
    )
    sse_client = AsyncSSEClient(sse_config)

    def on_operation_started(data):
      result.status = OperationStatus.RUNNING
      result.started_at = datetime.now()

    def on_operation_progress(data):
      progress = OperationProgress(
        message=data.get("message", "Processing..."),
        percentage=_progress_percent(data),
        current_step=data.get("current_step"),
        total_steps=data.get("total_steps"),
      )
      result.progress.append(progress)

      if options.on_progress:
        options.on_progress(progress)

    def on_queue_update(data):
      result.status = OperationStatus.QUEUED
      if options.on_queue_update:
        options.on_queue_update(
          data.get("position", 0), data.get("estimated_wait_seconds", 0)
        )

    def on_operation_completed(data):
      nonlocal completed
      result.status = OperationStatus.COMPLETED
      result.result = data.get("result")
      result.completed_at = datetime.now()
      result.execution_time_ms = data.get("execution_time_ms")
      completed = True

    def on_operation_error(err):
      nonlocal completed, error
      result.status = OperationStatus.FAILED
      result.error = err.get("message", err.get("error", "Unknown error"))
      result.completed_at = datetime.now()
      error = Exception(result.error)
      completed = True

    def on_operation_cancelled(_data=None):
      nonlocal completed
      result.status = OperationStatus.CANCELLED
      result.completed_at = datetime.now()
      completed = True

    def on_connection_error(err):
      # The stream failed, not the operation: `/status` gives the verdict.
      nonlocal stream_error
      stream_error = err

    # Register event handlers
    sse_client.on(EventType.OPERATION_STARTED.value, on_operation_started)
    sse_client.on(EventType.OPERATION_PROGRESS.value, on_operation_progress)
    sse_client.on(EventType.QUEUE_UPDATE.value, on_queue_update)
    sse_client.on(EventType.OPERATION_COMPLETED.value, on_operation_completed)
    sse_client.on(EventType.OPERATION_ERROR.value, on_operation_error)
    sse_client.on(EventType.OPERATION_CANCELLED.value, on_operation_cancelled)
    # Surface transport-level errors (bad status, dropped connection,
    # max retries exceeded) so the wait loop terminates instead of hanging.
    sse_client.on("error", on_connection_error)
    sse_client.on("max_retries_exceeded", on_connection_error)

    # Connect and monitor; connect() returns once the stream has ended.
    try:
      self.active_operations[operation_id] = sse_client
      self._waits.setdefault(operation_id, set()).add(wait)
      try:
        await asyncio.wait_for(sse_client.connect(operation_id), options.timeout)
      except asyncio.TimeoutError:
        raise TimeoutError(
          f"Operation {operation_id} timed out after {options.timeout}s"
        ) from None

      if not completed:
        # No verdict from the stream; the operation runs on, so ask `/status`.
        try:
          await asyncio.wait_for(
            self._follow_status(
              operation_id, result, options, deadline, stream_error, wait
            ),
            None if deadline is None else max(0.0, deadline - time.monotonic()),
          )
        except asyncio.TimeoutError:
          raise _timed_out(operation_id, options) from None

    finally:
      # Clean up
      _forget(self._waits, operation_id, wait)
      if operation_id in self.active_operations:
        await self.active_operations[operation_id].close()
        del self.active_operations[operation_id]

    return result

  def _rest_client(self) -> AuthenticatedClient:
    """A REST client for one call, carrying the credential current now."""
    return as_authenticated(
      Client(
        base_url=self.base_url,
        headers=resolve_auth_headers(self.config),
        timeout=request_timeout(self.config),
      )
    )

  async def _follow_status(
    self,
    operation_id: str,
    result: OperationResult,
    options: MonitorOptions,
    deadline: Optional[float],
    stream_error: Any,
    wait: Optional[Wait] = None,
  ) -> None:
    """Poll ``/status`` until the operation settles, the deadline passes, the
    caller stops the wait, or the check is refused or fails for too long."""
    outage = StatusOutage()
    wait = wait or Wait()
    while not wait.ends(result):
      asked_at = time.monotonic()
      status = await self.get_operation_status(operation_id)
      if _settle_from_status(result, status):
        return
      _raise_if_awaiting_input(operation_id, status)
      if not _status_failure(status):
        outage.answered()
      elif is_definite_refusal(status.get("http_status")) or outage.failed(asked_at):
        raise _no_verdict_error(operation_id, stream_error, status)
      await asyncio.sleep(_next_poll_delay(operation_id, options, deadline))

  async def get_operation_status(self, operation_id: str) -> Dict[str, Any]:
    """Get current status of an operation (async API call)"""
    from ..api.operations.get_operation_status import asyncio_detailed

    try:
      async with self._rest_client() as client:
        response = await asyncio_detailed(operation_id=operation_id, client=client)
      return _status_result(operation_id, response)
    except Exception as e:
      logger.warning("Failed to get status for operation %s: %s", operation_id, e)
      return {"operation_id": operation_id, "status": "error", "error": str(e)}

  async def cancel_operation(self, operation_id: str) -> bool:
    """Cancel an operation (async)"""
    from ..api.operations.cancel_operation import asyncio_detailed

    try:
      async with self._rest_client() as client:
        response = await asyncio_detailed(operation_id=operation_id, client=client)
      cancelled = _is_cancelled(response, _parsed_dict(response.parsed))
    except Exception as e:
      logger.warning("Failed to cancel operation %s: %s", operation_id, e)
      return False

    if cancelled:
      _stop_waits(self._waits.get(operation_id), cancelled)
    if operation_id in self.active_operations:
      await self.active_operations[operation_id].close()
      del self.active_operations[operation_id]

    return cancelled

  async def close_all(self):
    """Close all active operation monitors (async)"""
    for waits in self._waits.values():
      _stop_waits(waits)
    for sse_client in self.active_operations.values():
      await sse_client.close()
    self.active_operations.clear()

  async def close_operation(self, operation_id: str):
    """Close monitoring for a specific operation (async)"""
    _stop_waits(self._waits.get(operation_id))
    if operation_id in self.active_operations:
      await self.active_operations[operation_id].close()
      del self.active_operations[operation_id]
