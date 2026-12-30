"""RoboSystems Client Extensions for Python

Enhanced clients with SSE support for the RoboSystems API.
Provides seamless integration with streaming operations, queue management,
and advanced query capabilities.
"""

from .sse_client import SSEClient, EventType, SSEEvent, SSEConfig
from .query_client import (
  QueryClient,
  QueryResult,
  QueuedQueryResponse,
  QueryRequest,
  QueryOptions,
  QueuedQueryError,
  TruncatedResultWarning,
)
from .operator_client import (
  OperatorClient,
  OperatorResult,
  QueuedOperatorResponse,
  OperatorQueryRequest,
  OperatorOptions,
  QueuedOperatorError,
  OperatorRunError,
)
from .operation_client import (
  OperationClient,
  OperationOutcomeUnknownError,
  OperationStatus,
  OperationProgress,
  OperationResult,
)
from .file_client import (
  FileClient,
  FileUploadOptions,
  FileUploadResult,
  FileInfo,
)
from .table_client import (
  TableClient,
  TableInfo,
  QueryResult as TableQueryResult,
)
from .graph_client import (
  GraphClient,
  MaterializationOptions,
  MaterializationResult,
  GraphMetadata,
  InitialEntityData,
  GraphInfo,
)
from .investor_client import InvestorClient
from .ledger_client import LedgerClient, ReportBundleDownload
from .library_client import LIBRARY_GRAPH_ID, LibraryClient
from .facade import (
  RoboSystemsClients,
  RoboSystemsClientConfig,
  AsyncRoboSystemsClients,
)
from .utils import (
  QueryBuilder,
  ResultProcessor,
  CacheManager,
  ProgressTracker,
  DataBatcher,
  QueryStats,
  ConnectionInfo,
  estimate_query_cost,
  format_duration,
  validate_cypher_query,
)
from .auth_integration import (
  AuthenticatedClients,
  CookieAuthClients,
  TokenClients,
  create_clients,
  create_production_clients,
  create_development_clients,
)

# JWT Token utilities
from .token_utils import (
  TokenProvider,
  validate_jwt_format,
  extract_jwt_from_header,
  decode_jwt_payload,
  is_jwt_expired,
  get_jwt_claims,
  get_jwt_expiration,
  extract_token_from_environment,
  extract_token_from_cookie,
  find_valid_token,
  TokenManager,
  TokenSource,
)

# DataFrame utilities (optional - requires pandas)
try:
  from .dataframe_utils import (
    query_result_to_dataframe,
    DataFrameQueryClient,
    HAS_PANDAS,
  )

  # Re-export the imported functions for module API
  from .dataframe_utils import (
    parse_datetime_columns,
    stream_to_dataframe as _stream_to_dataframe,
    dataframe_to_cypher_params,
    export_query_to_csv,
    compare_dataframes,
  )
except ImportError:
  HAS_PANDAS = False
  DataFrameQueryClient = None
  # Set placeholders for optional functions
  query_result_to_dataframe = None
  parse_datetime_columns = None
  _stream_to_dataframe = None
  dataframe_to_cypher_params = None
  export_query_to_csv = None
  compare_dataframes = None

__all__ = [
  # Core extension classes
  "RoboSystemsClients",
  "RoboSystemsClientConfig",
  "AsyncRoboSystemsClients",
  "get_clients",
  # SSE Client
  "SSEClient",
  "EventType",
  "SSEEvent",
  "SSEConfig",
  # Query Client
  "QueryClient",
  "QueryResult",
  "QueuedQueryResponse",
  "QueryRequest",
  "QueryOptions",
  "QueuedQueryError",
  "TruncatedResultWarning",
  # AI Operator Client
  "OperatorClient",
  "OperatorResult",
  "QueuedOperatorResponse",
  "OperatorQueryRequest",
  "OperatorOptions",
  "QueuedOperatorError",
  "OperatorRunError",
  # Operation Client
  "OperationClient",
  "OperationOutcomeUnknownError",
  "OperationStatus",
  "OperationProgress",
  "OperationResult",
  # File Client
  "FileClient",
  "FileUploadOptions",
  "FileUploadResult",
  "FileInfo",
  # Table Client
  "TableClient",
  "TableInfo",
  "TableQueryResult",
  # Graph Client
  "GraphClient",
  "GraphMetadata",
  "InitialEntityData",
  "GraphInfo",
  "MaterializationOptions",
  "MaterializationResult",
  # Ledger Client
  "LedgerClient",
  "ReportBundleDownload",
  # Investor Client
  "InvestorClient",
  # Library Client
  "LibraryClient",
  "LIBRARY_GRAPH_ID",
  # Utilities
  "QueryBuilder",
  "ResultProcessor",
  "CacheManager",
  "ProgressTracker",
  "DataBatcher",
  "QueryStats",
  "ConnectionInfo",
  "estimate_query_cost",
  "format_duration",
  "validate_cypher_query",
  # Authentication Integration
  "AuthenticatedClients",
  "CookieAuthClients",
  "TokenClients",
  "create_clients",
  "create_production_clients",
  "create_development_clients",
  # JWT Token utilities
  "validate_jwt_format",
  "extract_jwt_from_header",
  "decode_jwt_payload",
  "is_jwt_expired",
  "get_jwt_claims",
  "get_jwt_expiration",
  "extract_token_from_environment",
  "extract_token_from_cookie",
  "find_valid_token",
  "TokenManager",
  "TokenProvider",
  "TokenSource",
  # DataFrame utilities (optional)
  "HAS_PANDAS",
  "DataFrameQueryClient",
]

# Lazy default clients instance. Constructed on first use, never at
# import time — an import-time singleton would bind the default
# localhost:8000 base URL (and an empty token) before the caller has a
# chance to configure anything. Mirrors the TypeScript client's
# `getClients()`.
_clients: RoboSystemsClients | None = None


def get_clients() -> RoboSystemsClients:
  """Return the shared default :class:`RoboSystemsClients` instance.

  Created lazily on first call with default configuration
  (``base_url="http://localhost:8000"``, no token). For configured
  instances, construct :class:`RoboSystemsClients` (or one of the
  ``auth_integration`` helpers) directly.
  """
  global _clients
  if _clients is None:
    _clients = RoboSystemsClients()
  return _clients


# Export convenience functions
def monitor_operation(operation_id: str, on_progress=None):
  """Monitor an operation using the default clients instance"""
  return get_clients().monitor_operation(operation_id, on_progress)


def execute_query(graph_id: str, query: str, parameters=None):
  """Execute a query using the default clients instance"""
  return get_clients().query.query(graph_id, query, parameters)


def stream_query(graph_id: str, query: str, parameters=None, chunk_size=None):
  """Stream a query using the default clients instance"""
  query_client = get_clients().query
  if chunk_size is None:
    return query_client.stream_query(graph_id, query, parameters)
  return query_client.stream_query(graph_id, query, parameters, chunk_size)


def operator_query(graph_id: str, message: str, context=None):
  """Execute an operator query using the default clients instance"""
  return get_clients().operator.query(graph_id, message, context)


# DataFrame convenience functions (if pandas is available)
if (
  HAS_PANDAS
  and query_result_to_dataframe is not None
  and _stream_to_dataframe is not None
):

  def query_to_dataframe(graph_id: str, query: str, parameters=None, **kwargs):
    """Execute query and return results as pandas DataFrame"""
    assert query_result_to_dataframe is not None
    result = execute_query(graph_id, query, parameters)
    return query_result_to_dataframe(result, **kwargs)

  def stream_to_dataframe(graph_id: str, query: str, parameters=None, chunk_size=10000):
    """Stream query results and return as pandas DataFrame"""
    assert _stream_to_dataframe is not None
    stream = stream_query(graph_id, query, parameters, chunk_size)
    return _stream_to_dataframe(stream, chunk_size)
