"""Enhanced Query Client with SSE support

Provides intelligent query execution with automatic strategy selection.
"""

import json
import warnings
from dataclasses import dataclass
from typing import (
  Dict,
  Any,
  Optional,
  Callable,
  AsyncIterator,
  Iterator,
  Union,
  Generator,
  List,
  Set,
)
from datetime import datetime

from ..api.query.execute_cypher import sync_detailed as execute_cypher_query
from ..api.query.execute_cypher import asyncio_detailed as execute_cypher_query_async
from ..models.cypher_statement_request import CypherStatementRequest
from ..client import Client
from .operation_client import (
  AsyncOperationClient,
  MonitorOptions,
  OperationClient,
  OperationOutcomeUnknownError,
  OperationResult,
  OperationStatus,
  Wait,
)
from .retry import request_timeout, retrying_client
from .sse_client import (
  SSEClient,
  AsyncSSEClient,
  SSEConfig,
  EventType,
  event_error_message,
)
from .token_utils import has_auth_header, resolve_auth_headers, resolve_config_token
from ..models.cypher_statement_request_parameters_type_0 import (
  CypherStatementRequestParametersType0,
)
from ..types import UNSET


# The longest the server lets one query run.
_MAX_QUERY_SECONDS = 300


def _status_code(response: Any) -> Optional[int]:
  """The HTTP status of a generated-client response, when it carries one."""
  code = getattr(response, "status_code", None)
  return int(code) if isinstance(code, int) else None


def _json_body(response: Any) -> Optional[Dict[str, Any]]:
  """The raw JSON body of a response as a dict, or ``None``."""
  content = getattr(response, "content", None)
  if not isinstance(content, (bytes, str)) or not content:
    return None
  try:
    body = json.loads(content)
  except ValueError:
    return None
  return body if isinstance(body, dict) else None


@dataclass
class QueryRequest:
  """Request object for queries"""

  query: str
  parameters: Optional[Dict[str, Any]] = None
  # Seconds the server may spend on the query, 300 at most; None leaves its default.
  timeout: Optional[int] = None


@dataclass
class QueryOptions:
  """Options for query execution"""

  mode: Optional[str] = "auto"  # 'auto', 'sync', 'async', 'stream'
  chunk_size: Optional[int] = None
  test_mode: Optional[bool] = None
  max_wait: Optional[int] = None
  on_queue_update: Optional[Callable[[int, int], None]] = None
  on_progress: Optional[Callable[[str], None]] = None


@dataclass
class QueryResult:
  """Result from query execution"""

  data: list
  columns: list
  row_count: int
  execution_time_ms: int
  graph_id: Optional[str] = None
  timestamp: Optional[str] = None
  # The server stopped at its row cap, so more rows may exist.
  truncated: bool = False


@dataclass
class QueuedQueryResponse:
  """Response when query is queued"""

  status: str
  operation_id: str
  queue_position: int
  estimated_wait_seconds: int
  message: str


class QueuedQueryError(Exception):
  """Exception thrown when query is queued and maxWait is 0"""

  def __init__(self, queue_info: QueuedQueryResponse):
    super().__init__("Query was queued")
    self.queue_info = queue_info


class TruncatedResultWarning(UserWarning):
  """Rows iterated from a query stop at the server's row cap; more may exist."""


def _warn_truncated(rows: int) -> None:
  warnings.warn(
    f"Query result stopped at the server's row cap after {rows} rows; "
    "more rows may exist",
    TruncatedResultWarning,
    stacklevel=3,
  )


class _QueryFailed(Exception):
  """A definitive answer from the endpoint that is not a result: raised as is."""


def _cypher_kwargs(
  graph_id: str, client: Any, body: CypherStatementRequest, options: QueryOptions
) -> Dict[str, Any]:
  return {
    "graph_id": graph_id,
    "client": client,
    "body": body,
    "mode": options.mode if options.mode else None,
    "chunk_size": options.chunk_size if options.chunk_size else 1000,
    "test_mode": options.test_mode if options.test_mode else False,
  }


def _statement_request(request: QueryRequest) -> CypherStatementRequest:
  body = CypherStatementRequest(
    query=request.query,
    parameters=CypherStatementRequestParametersType0.from_dict(
      request.parameters or {}
    ),
  )
  if request.timeout is not None and request.timeout > 0:
    # The server refuses a limit outside its range.
    body.timeout = max(1, min(_MAX_QUERY_SECONDS, int(request.timeout)))
  return body


def _queued_result(payload: Dict[str, Any]) -> QueryResult:
  """The result a queued query's operation carries."""
  rows = payload.get("data", [])
  return QueryResult(
    data=rows,
    columns=payload.get("columns", []),
    row_count=payload.get("row_count", len(rows)),
    execution_time_ms=payload.get("execution_time_ms", 0),
    graph_id=payload.get("graph_id"),
    timestamp=payload.get("timestamp", datetime.now().isoformat()),
    truncated=payload.get("truncated") is True,
  )


class _QueryFollower:
  """What a queued query's stream has said so far.

  Only a terminal event is a verdict. A stream that is refused, dropped or
  ended says nothing about the query, which runs on: `/status` decides.
  """

  def __init__(self, operation_id: str, options: QueryOptions):
    self.operation_id = operation_id
    self.options = options
    self.rows: List[Any] = []
    self.result: Optional[Dict[str, Any]] = None
    self.error: Optional[Exception] = None
    self.stream_error: Any = None
    self.closed_by_caller = False

  def listen(self, sse_client: Union[SSEClient, AsyncSSEClient]) -> None:
    sse_client.on(EventType.DATA_CHUNK.value, self._on_data_chunk)
    sse_client.on(EventType.QUEUE_UPDATE.value, self._on_queue_update)
    sse_client.on(EventType.OPERATION_PROGRESS.value, self._on_progress)
    sse_client.on(EventType.OPERATION_COMPLETED.value, self._on_completed)
    sse_client.on(EventType.OPERATION_ERROR.value, self._on_error)
    sse_client.on(EventType.OPERATION_CANCELLED.value, self._on_cancelled)
    sse_client.on("error", self._on_stream_error)
    sse_client.on("max_retries_exceeded", self._on_stream_error)
    sse_client.on("closed", self._on_closed)

  def _on_data_chunk(self, data: Any) -> None:
    if isinstance(data.get("rows"), list):
      self.rows.extend(data["rows"])
    elif isinstance(data.get("data"), list):
      self.rows.extend(data["data"])

  def _on_queue_update(self, data: Any) -> None:
    if self.options.on_queue_update:
      self.options.on_queue_update(
        data.get("position", 0), data.get("estimated_wait_seconds", 0)
      )

  def _on_progress(self, data: Any) -> None:
    if self.options.on_progress:
      self.options.on_progress(data.get("message", "Processing..."))

  def _on_completed(self, data: Any) -> None:
    self.result = data.get("result", data) or {}

  def _on_error(self, err: Any) -> None:
    self.error = Exception(event_error_message(err))

  def _on_cancelled(self, _data: Any = None) -> None:
    self.error = Exception("Query cancelled")

  def _on_stream_error(self, err: Any) -> None:
    self.stream_error = err

  def _on_closed(self, _data: Any = None) -> None:
    # The stream also closes itself, but only after reporting why.
    self.closed_by_caller = self.stream_error is None

  def has_verdict(self) -> bool:
    """Whether the stream settled the query; raises what it settled as.

    A stream the caller closed has none, and is not followed further.
    """
    if self.error is not None:
      raise self.error
    if self.result is None and self.closed_by_caller:
      raise OperationOutcomeUnknownError(
        f"Query stream for operation {self.operation_id} ended before a result"
      )
    return self.result is not None

  def settle(self, outcome: OperationResult) -> None:
    """Take the verdict `/status` gave. Its result is whole, so rows already
    streamed are dropped rather than repeated."""
    if outcome.status is OperationStatus.CANCELLED:
      raise Exception("Query cancelled")
    if outcome.status is OperationStatus.FAILED:
      raise Exception(outcome.error or "Query failed")
    self.rows = []
    self.result = outcome.result or {}

  def all_rows(self) -> List[Any]:
    result = self.result or {}
    rows = self.rows + (result.get("data") or [])
    if result.get("truncated") is True:
      _warn_truncated(len(rows))
    return rows


def _wrap_query_error(error: Exception) -> Exception:
  error_msg = str(error)
  if "401" in error_msg or "403" in error_msg or "unauthorized" in error_msg.lower():
    return Exception(f"Authentication failed during query execution: {error_msg}")
  return Exception(f"Query execution failed: {error_msg}")


def _notify_queued(queued: QueuedQueryResponse, options: QueryOptions) -> None:
  """Report the queue position, and stop here when the caller will not wait."""
  if options.on_queue_update:
    options.on_queue_update(queued.queue_position, queued.estimated_wait_seconds)
  if options.max_wait == 0:
    raise QueuedQueryError(queued)


def _interpret_response(
  response: Any, graph_id: str
) -> Union[QueryResult, QueuedQueryResponse]:
  """Classify a `/query/cypher` response: a result, or a queued query.

  Raises :class:`_QueryFailed` for an error status or an unreadable body.
  """
  # Check if this is an NDJSON streaming response (parsed will be None for NDJSON)
  if (
    hasattr(response, "headers")
    and (
      "application/x-ndjson" in response.headers.get("content-type", "")
      or response.headers.get("x-stream-format") == "ndjson"
    )
  ) or (
    hasattr(response, "parsed")
    and response.parsed is None
    and response.status_code == 200
  ):
    return _parse_ndjson_response(response, graph_id)

  # A queued query answers 202, which the generated parser yields as None;
  # its body (operation id, queue position) is on the raw response.
  data = getattr(response, "parsed", None)
  if data is None and _status_code(response) == 202:
    data = _json_body(response)

  if data:
    if isinstance(data, dict):
      if "data" in data and "columns" in data:
        return QueryResult(
          data=data["data"],
          columns=data["columns"],
          row_count=data.get("row_count", len(data["data"])),
          execution_time_ms=data.get("execution_time_ms", 0),
          graph_id=graph_id,
          timestamp=data.get("timestamp", datetime.now().isoformat()),
          truncated=data.get("truncated") is True,
        )
      if data.get("status") == "queued" and "operation_id" in data:
        return QueuedQueryResponse(
          status=data["status"],
          operation_id=data["operation_id"],
          queue_position=data.get("queue_position", 0),
          estimated_wait_seconds=data.get("estimated_wait_seconds", 0),
          message=data.get("message", "Query queued"),
        )
    elif hasattr(data, "data") and hasattr(data, "columns"):
      # attrs object - access attributes directly
      raw_data = data.data if data.data is not UNSET else []
      result_data = []
      for item in raw_data:
        if hasattr(item, "to_dict"):
          result_data.append(item.to_dict())
        elif hasattr(item, "additional_properties"):
          result_data.append(item.additional_properties)
        else:
          result_data.append(item)
      return QueryResult(
        data=result_data,
        columns=data.columns if data.columns is not UNSET else [],
        row_count=data.row_count if data.row_count is not UNSET else len(result_data),
        execution_time_ms=(
          data.execution_time_ms if data.execution_time_ms is not UNSET else 0
        ),
        graph_id=graph_id,
        timestamp=(
          data.timestamp if data.timestamp is not UNSET else datetime.now().isoformat()
        ),
        truncated=getattr(data, "truncated", False) is True,
      )
    elif (
      hasattr(data, "status")
      and hasattr(data, "operation_id")
      and getattr(data, "status", None) == "queued"
    ):
      return QueuedQueryResponse(
        status=data.status,
        operation_id=data.operation_id,
        queue_position=data.queue_position
        if hasattr(data, "queue_position") and data.queue_position is not UNSET
        else 0,
        estimated_wait_seconds=data.estimated_wait_seconds
        if hasattr(data, "estimated_wait_seconds")
        and data.estimated_wait_seconds is not UNSET
        else 0,
        message=data.message
        if hasattr(data, "message") and data.message is not UNSET
        else "Query queued",
      )

  # Error responses (4xx/5xx)
  code = _status_code(response)
  if code is not None and code >= 400:
    detail: Any = f"HTTP {code}"
    try:
      body = (
        response.content.decode("utf-8")
        if isinstance(response.content, bytes)
        else str(response.content)
      )
      error_data = json.loads(body)
      detail = error_data.get("detail", error_data.get("message", body))
    except Exception:
      pass
    raise _QueryFailed(f"Query failed ({code}): {detail}")

  raise _QueryFailed("Unexpected response format from query endpoint")


def _parse_ndjson_response(response: Any, graph_id: str) -> QueryResult:
  """Parse NDJSON streaming response and aggregate into QueryResult.

  Raises :class:`_QueryFailed` when the server reports an error in the
  stream, or when an NDJSON stream ends without its final ``complete``
  chunk: either way the rows received are not the whole result.
  """
  import json

  all_data = []
  columns = None
  total_rows = 0
  execution_time_ms = 0
  completed = False
  truncated = False
  headers = getattr(response, "headers", None) or {}
  is_ndjson = (
    "application/x-ndjson" in str(headers.get("content-type") or "")
    or str(headers.get("x-stream-format") or "") == "ndjson"
  )

  # Parse NDJSON line by line
  content = (
    response.content.decode("utf-8")
    if isinstance(response.content, bytes)
    else response.content
  )

  for line in content.strip().split("\n"):
    if not line.strip():
      continue

    try:
      chunk = json.loads(line)
    except json.JSONDecodeError as e:
      raise Exception(f"Failed to parse NDJSON line: {e}")

    if isinstance(chunk, dict) and chunk.get("error"):
      raise _QueryFailed(
        f"Query failed after {total_rows} rows: {chunk['error']}"
        + (f" ({chunk['error_type']})" if chunk.get("error_type") else "")
      )

    if isinstance(chunk, dict) and chunk.get("complete") is True:
      completed = True

    if isinstance(chunk, dict) and chunk.get("truncated") is True:
      truncated = True

    # Extract columns from first chunk
    if columns is None and "columns" in chunk:
      columns = chunk["columns"]

    # Aggregate data rows (NDJSON uses "rows", regular JSON uses "data")
    if "rows" in chunk:
      all_data.extend(chunk["rows"])
      total_rows += len(chunk["rows"])
    elif "data" in chunk:
      all_data.extend(chunk["data"])
      total_rows += len(chunk["data"])

    # Track execution time (use max from all chunks)
    if "execution_time_ms" in chunk:
      execution_time_ms = max(execution_time_ms, chunk["execution_time_ms"])

  if is_ndjson and not completed:
    raise _QueryFailed(
      f"Query stream ended before the query completed ({total_rows} rows received)"
    )

  # Return aggregated result
  return QueryResult(
    data=all_data,
    columns=columns or [],
    row_count=total_rows,
    execution_time_ms=execution_time_ms,
    graph_id=graph_id,
    timestamp=datetime.now().isoformat(),
    truncated=truncated,
  )


class QueryClient:
  """Enhanced query client with SSE streaming support"""

  def __init__(self, config: Dict[str, Any]):
    self.config = config
    self.base_url = config["base_url"]
    self.headers = config.get("headers", {})
    # Get token from config if passed by parent
    self.token = config.get("token")
    self.sse_client: Optional[SSEClient] = None
    self._waits: Set[Wait] = set()

  def _rest_client(self, server_limit: Optional[float] = None) -> Client:
    """A REST client for one call, carrying the credential current now."""
    if not resolve_config_token(self.config):
      raise Exception("No API key provided. Set X-API-Key in headers.")
    return retrying_client(
      base_url=self.base_url,
      headers=resolve_auth_headers(self.config),
      config=self.config,
      server_limit=server_limit,
    )

  def _sse_config(self) -> SSEConfig:
    """Stream config for one connect; headers carry the credential current now."""
    return SSEConfig(base_url=self.base_url, headers=resolve_auth_headers(self.config))

  def execute_query(
    self, graph_id: str, request: QueryRequest, options: Optional[QueryOptions] = None
  ) -> Union[QueryResult, Iterator[Any]]:
    """Execute a query with intelligent strategy selection"""
    if options is None:
      options = QueryOptions()

    query_request = _statement_request(request)

    # Execute the query through the generated client, with the credential
    # current now (`token_provider` wins over the static token).
    client = self._rest_client(request.timeout)

    try:
      response = execute_cypher_query(
        **_cypher_kwargs(graph_id, client, query_request, options)
      )
      outcome = _interpret_response(response, graph_id)
      if isinstance(outcome, QueryResult):
        return outcome

      _notify_queued(outcome, options)
      if options.mode == "stream":
        return self._stream_query_results(outcome.operation_id, options)
      return self._wait_for_query_completion(outcome.operation_id, options)

    except (QueuedQueryError, _QueryFailed, OperationOutcomeUnknownError):
      raise
    except Exception as e:
      raise _wrap_query_error(e) from e

  def _parse_ndjson_response(self, response, graph_id: str) -> QueryResult:
    """Parse NDJSON streaming response and aggregate into QueryResult"""
    return _parse_ndjson_response(response, graph_id)

  def _follow(self, operation_id: str, options: QueryOptions) -> _QueryFollower:
    """Follow a queued query to its verdict: over the stream, else `/status`."""
    follower = _QueryFollower(operation_id, options)
    # Headers are resolved per connect so a rotated JWT reaches the stream.
    sse_client = SSEClient(self._sse_config())
    self.sse_client = sse_client
    follower.listen(sse_client)

    # connect() is blocking: it returns once the stream has ended (or never
    # opened).
    try:
      sse_client.connect(operation_id)
      if follower.has_verdict():
        return follower
    finally:
      sse_client.close()
      if self.sse_client is sse_client:
        self.sse_client = None

    outcome = OperationResult(operation_id, OperationStatus.PENDING)
    wait = Wait()
    self._waits.add(wait)
    try:
      OperationClient(self.config)._follow_status(
        operation_id, outcome, MonitorOptions(), None, follower.stream_error, wait
      )
    finally:
      self._waits.discard(wait)
    follower.settle(outcome)
    return follower

  def _stream_query_results(
    self, operation_id: str, options: QueryOptions
  ) -> Iterator[Any]:
    """Yield a queued query's rows once its stream has ended."""
    yield from self._follow(operation_id, options).all_rows()

  def _wait_for_query_completion(
    self, operation_id: str, options: QueryOptions
  ) -> QueryResult:
    """Wait for a queued query's completion and return its result."""
    return _queued_result(self._follow(operation_id, options).result or {})

  def query(
    self, graph_id: str, cypher: str, parameters: Optional[Dict[str, Any]] = None
  ) -> QueryResult:
    """Convenience method for simple queries"""
    request = QueryRequest(query=cypher, parameters=parameters)
    result = self.execute_query(graph_id, request, QueryOptions(mode="auto"))
    if isinstance(result, QueryResult):
      return result
    else:
      # If it's an iterator, collect all results
      data = list(result)
      return QueryResult(
        data=data,
        columns=[],  # Would need to extract from first chunk
        row_count=len(data),
        execution_time_ms=0,
        graph_id=graph_id,
        timestamp=datetime.now().isoformat(),
      )

  def stream_query(
    self,
    graph_id: str,
    cypher: str,
    parameters: Optional[Dict[str, Any]] = None,
    chunk_size: int = 1000,
    on_progress: Optional[Callable[[int, Optional[int]], None]] = None,
  ) -> Generator[Any, None, None]:
    """Iterate a query's rows, with progress tracking.

    Not incremental: the whole result is collected first, from the NDJSON
    response or a queued query's SSE stream, and then yielded row by row,
    so memory use is the size of the full result. A result the server cut at
    its row cap ends with a :class:`TruncatedResultWarning`.

    Args:
        graph_id: Graph ID to query
        cypher: Cypher query string
        parameters: Query parameters
        chunk_size: Rows per chunk the server sends, and how often on_progress fires
        on_progress: Callback for progress updates (current, total)

    Yields:
        Individual records from query results

    Example:
        >>> def progress(current, total):
        ...     print(f"Processed {current}/{total} records")
        >>> for record in query_client.stream_query(
        ...     'graph_id',
        ...     'MATCH (n) RETURN n',
        ...     chunk_size=100,
        ...     on_progress=progress
        ... ):
        ...     process_record(record)
    """
    request = QueryRequest(query=cypher, parameters=parameters)
    result = self.execute_query(
      graph_id, request, QueryOptions(mode="stream", chunk_size=chunk_size)
    )

    count = 0
    if isinstance(result, Iterator):
      for item in result:
        count += 1
        if on_progress and count % chunk_size == 0:
          on_progress(count, None)  # Total unknown in streaming
        yield item
    else:
      # If not streaming, yield all results at once
      total = len(result.data)
      for item in result.data:
        count += 1
        if on_progress:
          on_progress(count, total)
        yield item
      if result.truncated:
        _warn_truncated(total)

  def query_batch(
    self,
    graph_id: str,
    queries: List[str],
    parameters_list: Optional[List[Optional[Dict[str, Any]]]] = None,
    parallel: bool = False,
  ) -> List[Union[QueryResult, Dict[str, Any]]]:
    """Execute multiple queries in batch

    Args:
        graph_id: Graph ID to query
        queries: List of Cypher query strings
        parameters_list: List of parameter dicts (one per query)
        parallel: Execute queries in parallel (experimental)

    Returns:
        List of QueryResult objects or error dicts

    Example:
        >>> results = query_client.query_batch('graph_id', [
        ...     'MATCH (n:Person) RETURN count(n)',
        ...     'MATCH (c:Company) RETURN count(c)'
        ... ])
    """
    if parameters_list is None:
      # Create a list of None values for each query
      parameters_list = [None for _ in queries]

    if len(queries) != len(parameters_list):
      raise ValueError("queries and parameters_list must have same length")

    results = []
    for query, params in zip(queries, parameters_list):
      try:
        result = self.query(graph_id, query, params)
        results.append(result)
      except Exception as e:
        # Store error as result
        results.append({"error": str(e), "query": query})

    return results

  def close(self):
    """End any queued query's wait, and its stream"""
    for wait in list(self._waits):
      wait.stop()
    if self.sse_client:
      self.sse_client.close()
      self.sse_client = None


class AsyncQueryClient:
  """Async version of the query client"""

  def __init__(self, config: Dict[str, Any]):
    self.config = config
    self.base_url = config["base_url"]
    self.headers = config.get("headers", {})
    self.token = config.get("token")
    self.sse_client: Optional[AsyncSSEClient] = None
    self._waits: Set[Wait] = set()

  def _rest_client(self, server_limit: Optional[float] = None) -> Client:
    """A REST client for one call, carrying the credential current now."""
    headers = resolve_auth_headers(self.config)
    if not has_auth_header(headers):
      raise Exception("No API key provided. Set X-API-Key in headers.")
    return Client(
      base_url=self.base_url,
      headers=headers,
      timeout=request_timeout(self.config, server_limit),
    )

  def _sse_config(self) -> SSEConfig:
    """Stream config for one connect; headers carry the credential current now."""
    return SSEConfig(base_url=self.base_url, headers=resolve_auth_headers(self.config))

  async def execute_query(
    self, graph_id: str, request: QueryRequest, options: Optional[QueryOptions] = None
  ) -> Union[QueryResult, AsyncIterator[Any]]:
    """Execute a query asynchronously.

    Same contract as :meth:`QueryClient.execute_query`: a result, or for a
    queued query (202) the SSE-followed result — an async iterator of rows
    under ``mode="stream"``.
    """
    if options is None:
      options = QueryOptions()

    query_request = _statement_request(request)

    try:
      async with self._rest_client(request.timeout) as client:
        response = await execute_cypher_query_async(
          **_cypher_kwargs(graph_id, client, query_request, options)
        )
      outcome = _interpret_response(response, graph_id)
      if isinstance(outcome, QueryResult):
        return outcome

      _notify_queued(outcome, options)
      if options.mode == "stream":
        return self._stream_query_results(outcome.operation_id, options)
      return await self._wait_for_query_completion(outcome.operation_id, options)

    except (QueuedQueryError, _QueryFailed, OperationOutcomeUnknownError):
      raise
    except Exception as e:
      raise _wrap_query_error(e) from e

  async def _follow(self, operation_id: str, options: QueryOptions) -> _QueryFollower:
    """Follow a queued query to its verdict: over the stream, else `/status`."""
    follower = _QueryFollower(operation_id, options)
    sse_client = AsyncSSEClient(self._sse_config())
    self.sse_client = sse_client
    follower.listen(sse_client)

    # connect() returns once the stream has ended (or never opened).
    try:
      await sse_client.connect(operation_id)
      if follower.has_verdict():
        return follower
    finally:
      await sse_client.close()
      if self.sse_client is sse_client:
        self.sse_client = None

    outcome = OperationResult(operation_id, OperationStatus.PENDING)
    wait = Wait()
    self._waits.add(wait)
    try:
      await AsyncOperationClient(self.config)._follow_status(
        operation_id, outcome, MonitorOptions(), None, follower.stream_error, wait
      )
    finally:
      self._waits.discard(wait)
    follower.settle(outcome)
    return follower

  async def _wait_for_query_completion(
    self, operation_id: str, options: QueryOptions
  ) -> QueryResult:
    """Wait for a queued query's completion and return its result."""
    return _queued_result((await self._follow(operation_id, options)).result or {})

  async def _stream_query_results(
    self, operation_id: str, options: QueryOptions
  ) -> AsyncIterator[Any]:
    """Yield a queued query's rows once its stream has ended."""
    for item in (await self._follow(operation_id, options)).all_rows():
      yield item

  async def query(
    self, graph_id: str, cypher: str, parameters: Optional[Dict[str, Any]] = None
  ) -> QueryResult:
    """Async convenience method for simple queries"""
    request = QueryRequest(query=cypher, parameters=parameters)
    result = await self.execute_query(graph_id, request, QueryOptions(mode="auto"))
    if isinstance(result, QueryResult):
      return result
    data = [item async for item in result]
    return QueryResult(
      data=data,
      columns=[],
      row_count=len(data),
      execution_time_ms=0,
      graph_id=graph_id,
      timestamp=datetime.now().isoformat(),
    )

  async def stream_query(
    self,
    graph_id: str,
    cypher: str,
    parameters: Optional[Dict[str, Any]] = None,
    chunk_size: int = 1000,
  ) -> AsyncIterator[Any]:
    """Async streaming query for large results.

    Rows are yielded once the query's stream has ended — the same
    buffering :meth:`QueryClient.stream_query` does — or straight from the
    result when the query answered inline.
    """
    request = QueryRequest(query=cypher, parameters=parameters)
    result = await self.execute_query(
      graph_id, request, QueryOptions(mode="stream", chunk_size=chunk_size)
    )
    if isinstance(result, QueryResult):
      for item in result.data:
        yield item
      if result.truncated:
        _warn_truncated(len(result.data))
    else:
      async for item in result:
        yield item

  async def close(self):
    """End any queued query's wait, and its stream"""
    for wait in list(self._waits):
      wait.stop()
    if self.sse_client:
      await self.sse_client.close()
      self.sse_client = None
