"""RoboSystems Client Extensions - Main entry point

Enhanced clients with SSE support for the RoboSystems API.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Callable

from .query_client import QueryClient
from .operator_client import OperatorClient
from .operation_client import OperationClient
from .file_client import FileClient
from .document_client import DocumentClient
from .table_client import TableClient
from .graph_client import GraphClient
from .investor_client import InvestorClient
from .token_utils import resolve_auth_headers
from .ledger_client import LedgerClient
from .library_client import LibraryClient
from .sse_client import SSEClient


@dataclass
class RoboSystemsClientConfig:
  """Configuration for RoboSystems extensions"""

  base_url: Optional[str] = None
  headers: Optional[Dict[str, str]] = field(default=None, repr=False)
  max_retries: int = 5
  retry_delay: int = 1000
  timeout: int = 60  # seconds, per connect/read/write, on every REST and GraphQL call
  # Where the client reaches S3 when that is not the host the API signed for.
  s3_endpoint_url: Optional[str] = None
  # Zero-arg callable returning the current auth credential, consulted
  # on every request by the GraphQL-backed facades (ledger / investor /
  # library). Wins over the static token when set — use it when the
  # credential rotates (short-lived JWTs), so refreshes are picked up
  # without rebuilding the clients. Mirrors the TypeScript client's
  # `tokenProvider`. See `token_utils.TokenProvider`.
  token_provider: Optional[Callable[[], Optional[str]]] = field(
    default=None, repr=False
  )


def _header_credential(headers: Dict[str, str]) -> Optional[str]:
  """The credential in ``X-API-Key`` or ``Authorization: Bearer``, any case."""
  for name, value in headers.items():
    if not value:
      continue
    if name.lower() == "x-api-key":
      return value
    if name.lower() == "authorization" and value.lower().startswith("bearer "):
      return value[7:]
  return None


class RoboSystemsClients:
  """Main extensions class providing enhanced RoboSystems API functionality"""

  def __init__(self, config: Optional[RoboSystemsClientConfig] = None):
    if config is None:
      config = RoboSystemsClientConfig()

    # Get base URL from config or use default
    self.config = {
      "base_url": config.base_url or "http://localhost:8000",
      "headers": dict(config.headers or {}),
      "max_retries": config.max_retries,
      "retry_delay": config.retry_delay,
      "timeout": config.timeout,
      "s3_endpoint_url": config.s3_endpoint_url,
      "token_provider": config.token_provider,
    }

    # Pass a credential set in the headers (by the auth classes, or by hand)
    # to the child clients.
    token = _header_credential(self.config["headers"])
    if token:
      self.config["token"] = token

    # Initialize clients
    self.query = QueryClient(self.config)
    self.operator = OperatorClient(self.config)
    self.operations = OperationClient(self.config)
    self.files = FileClient(self.config)
    self.tables = TableClient(self.config)
    self.documents = DocumentClient(self.config)
    self.graphs = GraphClient(self.config)
    self.ledger = LedgerClient(self.config)
    self.investor = InvestorClient(self.config)
    # Library reads accept graph_id per-call — pass either the
    # "library" sentinel (canonical) or any tenant graph_id (tenant
    # library copy + CoA).
    self.library = LibraryClient(self.config)
    self.reports = self.ledger  # backward compat alias

  def monitor_operation(
    self, operation_id: str, on_progress: Optional[Callable] = None
  ) -> Any:
    """Convenience method to monitor any operation"""
    from .operation_client import MonitorOptions

    options = MonitorOptions(on_progress=on_progress)
    return self.operations.monitor_operation(operation_id, options)

  def create_sse_client(self) -> SSEClient:
    """Create custom SSE client for advanced use cases"""
    from .sse_client import SSEConfig

    # Headers resolved now, so a `token_provider` credential reaches the stream.
    sse_config = SSEConfig(
      base_url=self.config["base_url"],
      headers=resolve_auth_headers(self.config),
      max_retries=self.config["max_retries"],
      retry_delay=self.config["retry_delay"],
      timeout=self.config["timeout"],
    )

    return SSEClient(sse_config)

  def close(self):
    """Clean up all active connections"""
    self.query.close()
    self.operator.close()
    self.operations.close_all()
    for facade in (self.files, self.tables, self.documents):
      close = getattr(facade, "close", None)
      if close is not None:
        close()
    self.graphs.close()

  # Convenience methods that delegate to the appropriate clients
  def execute_query(
    self, graph_id: str, query: str, parameters: Optional[Dict[str, Any]] = None
  ):
    """Execute a query using the query client"""
    return self.query.query(graph_id, query, parameters)

  def stream_query(
    self,
    graph_id: str,
    query: str,
    parameters: Optional[Dict[str, Any]] = None,
    chunk_size: int = 1000,
  ):
    """Stream a query using the query client"""
    return self.query.stream_query(graph_id, query, parameters, chunk_size)

  def get_operation_status(self, operation_id: str):
    """Get operation status using the operation client"""
    return self.operations.get_operation_status(operation_id)

  def cancel_operation(self, operation_id: str):
    """Cancel an operation using the operation client"""
    return self.operations.cancel_operation(operation_id)


class AsyncRoboSystemsClients:
  """Async version of the extensions class"""

  def __init__(self, config: Optional[RoboSystemsClientConfig] = None):
    if config is None:
      config = RoboSystemsClientConfig()

    self.config = {
      "base_url": config.base_url or "http://localhost:8000",
      "headers": config.headers or {},
      "max_retries": config.max_retries,
      "retry_delay": config.retry_delay,
      "timeout": config.timeout,
      "token_provider": config.token_provider,
    }

    # Initialize async clients
    from .query_client import AsyncQueryClient
    from .operation_client import AsyncOperationClient

    self.query = AsyncQueryClient(self.config)
    self.operations = AsyncOperationClient(self.config)

  async def monitor_operation(
    self, operation_id: str, on_progress: Optional[Callable] = None
  ) -> Any:
    """Convenience method to monitor any operation (async)"""
    from .operation_client import MonitorOptions

    options = MonitorOptions(on_progress=on_progress)
    return await self.operations.monitor_operation(operation_id, options)

  def create_sse_client(self):
    """Create custom async SSE client for advanced use cases"""
    from .sse_client import AsyncSSEClient, SSEConfig

    # Headers resolved now, so a `token_provider` credential reaches the stream.
    sse_config = SSEConfig(
      base_url=self.config["base_url"],
      headers=resolve_auth_headers(self.config),
      max_retries=self.config["max_retries"],
      retry_delay=self.config["retry_delay"],
      timeout=self.config["timeout"],
    )

    return AsyncSSEClient(sse_config)

  async def close(self):
    """Clean up all active connections (async)"""
    await self.query.close()
    await self.operations.close_all()

  async def execute_query(
    self, graph_id: str, query: str, parameters: Optional[Dict[str, Any]] = None
  ):
    """Execute a query using the async query client"""
    return await self.query.query(graph_id, query, parameters)

  async def stream_query(
    self,
    graph_id: str,
    query: str,
    parameters: Optional[Dict[str, Any]] = None,
    chunk_size: int = 1000,
  ):
    """Stream a query using the async query client"""
    async for item in self.query.stream_query(graph_id, query, parameters, chunk_size):
      yield item

  async def get_operation_status(self, operation_id: str):
    """Get operation status using the async operation client"""
    return await self.operations.get_operation_status(operation_id)

  async def cancel_operation(self, operation_id: str):
    """Cancel an operation using the async operation client"""
    return await self.operations.cancel_operation(operation_id)
