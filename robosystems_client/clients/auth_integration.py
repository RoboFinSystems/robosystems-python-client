"""Authentication Integration for RoboSystems Client Extensions

Provides proper integration with the generated Client authentication system.
"""

import dataclasses
from typing import Dict, Any, Optional
from ..client import Client, AuthenticatedClient
from .facade import RoboSystemsClients, RoboSystemsClientConfig
from .retry import request_timeout
from .token_utils import apply_auth_header


def _apply_auth_header(headers: Dict[str, str], credential: str) -> None:
  """Set the correct auth header for a credential, routed by shape.

  Thin alias of :func:`token_utils.apply_auth_header`, which the per-call
  header resolver in the SSE-backed clients shares — one routing rule.
  """
  apply_auth_header(headers, credential)


def _own_config(
  config: Optional[RoboSystemsClientConfig], base_url: Optional[str]
) -> RoboSystemsClientConfig:
  """A copy of the caller's config for this client to fill in.

  The credential is written into the copy's headers, so one config can seed
  several clients (one per tenant, say) without each overwriting the others.
  """
  config = config or RoboSystemsClientConfig()
  return dataclasses.replace(
    config,
    base_url=base_url or config.base_url or "https://api.robosystems.ai",
    headers=dict(config.headers or {}),
  )


def _build_sdk_client(
  base_url: str, credential: str, headers: Dict[str, str], timeout: int | None = None
):
  """Build an :class:`AuthenticatedClient` with prefix-routed auth.

  Mirrors ``_apply_auth_header``: ``rfs…`` keys ride in ``X-API-Key``
  (no prefix); anything else rides in ``Authorization: Bearer …``.
  """
  request_limit = request_timeout({"timeout": timeout})
  if credential.startswith("rfs"):
    return AuthenticatedClient(
      base_url=base_url,
      token=credential,
      prefix="",
      auth_header_name="X-API-Key",
      headers=headers,
      timeout=request_limit,
    )
  return AuthenticatedClient(
    base_url=base_url, token=credential, headers=headers, timeout=request_limit
  )


class AuthenticatedClients(RoboSystemsClients):
  """Extensions with proper authentication integration"""

  def __init__(
    self,
    api_key: str,
    config: Optional[RoboSystemsClientConfig] = None,
    base_url: Optional[str] = None,
  ):
    """Initialize extensions with API key authentication

    Args:
        api_key: RoboSystems API key
        config: Extension configuration
        base_url: API base URL (defaults to production)
    """
    config = _own_config(config, base_url)

    # Add the authentication header, routed by credential shape —
    # rfs… API keys go in X-API-Key, JWTs in Authorization: Bearer.
    # Never both: the copy in the wrong header is guaranteed-invalid.
    assert config.headers is not None and config.base_url is not None
    _apply_auth_header(config.headers, api_key)

    # Store the token for later use by child clients
    self._token = api_key

    super().__init__(config)

    # Store authenticated client for SDK operations
    self._authenticated_client = _build_sdk_client(
      config.base_url, api_key, config.headers, config.timeout
    )

  @property
  def authenticated_client(self) -> AuthenticatedClient:
    """Get the authenticated client for direct SDK operations"""
    return self._authenticated_client

  def execute_cypher_query(
    self, graph_id: str, query: str, parameters: Optional[Dict[str, Any]] = None
  ):
    """Execute Cypher query using authenticated SDK client.

    A query the API queues (202) is followed over its SSE stream to the
    result, as :meth:`QueryClient.execute_query` does. ``truncated`` is true
    when the server stopped at its row cap, so more rows may exist.
    """
    from ..api.query.execute_cypher import sync_detailed
    from ..models.cypher_statement_request import CypherStatementRequest
    from ..models.cypher_statement_request_parameters_type_0 import (
      CypherStatementRequestParametersType0,
    )
    from .query_client import QueryOptions, QueryResult, _interpret_response

    request = CypherStatementRequest(
      query=query,
      parameters=CypherStatementRequestParametersType0.from_dict(parameters or {}),
    )

    # Execute the query
    response = sync_detailed(
      graph_id=graph_id,
      client=self._authenticated_client,
      body=request,
    )

    outcome = _interpret_response(response, graph_id)
    if not isinstance(outcome, QueryResult):
      outcome = self.query._wait_for_query_completion(
        outcome.operation_id, QueryOptions()
      )
    return {
      "data": outcome.data,
      "columns": outcome.columns,
      "row_count": outcome.row_count,
      "execution_time_ms": outcome.execution_time_ms,
      "truncated": outcome.truncated,
    }


class CookieAuthClients(RoboSystemsClients):
  """Extensions with cookie-based authentication"""

  def __init__(
    self,
    cookies: Dict[str, str],
    config: Optional[RoboSystemsClientConfig] = None,
    base_url: Optional[str] = None,
  ):
    """Initialize extensions with cookie authentication

    Args:
        cookies: Authentication cookies (e.g., {'auth-token': 'token_value'})
        config: Extension configuration
        base_url: API base URL
    """
    config = _own_config(config, base_url)

    # The session cookie's token is a JWT: the facades send it as a bearer
    # credential, since they make their own requests without the cookies.
    self._token = cookies.get("auth-token")
    assert config.base_url is not None
    if self._token:
      assert config.headers is not None
      _apply_auth_header(config.headers, self._token)

    super().__init__(config)

    # Store cookies for requests
    self._cookies = cookies

    # Create client with cookies
    self._client = Client(
      base_url=config.base_url,
      cookies=cookies,
      headers=config.headers or {},
      timeout=request_timeout({"timeout": config.timeout}),
    )

  @property
  def client(self) -> Client:
    """Get the client for cookie-based operations"""
    return self._client


class TokenClients(RoboSystemsClients):
  """Extensions with JWT/Bearer token authentication"""

  def __init__(
    self,
    token: str,
    config: Optional[RoboSystemsClientConfig] = None,
    base_url: Optional[str] = None,
  ):
    """Initialize extensions with JWT token

    Args:
        token: JWT or Bearer token
        config: Extension configuration
        base_url: API base URL
    """
    config = _own_config(config, base_url)

    # Add the authentication header, routed by credential shape.
    # JWTs (the expected input here) ride in Authorization: Bearer;
    # if a caller hands this class an rfs… API key anyway, route it
    # to X-API-Key instead of sending a guaranteed-invalid Bearer.
    assert config.headers is not None and config.base_url is not None
    _apply_auth_header(config.headers, token)

    # Store the token for later use by child clients
    self._token = token

    super().__init__(config)

    # Store authenticated client
    self._authenticated_client = _build_sdk_client(
      config.base_url, token, config.headers, config.timeout
    )

  @property
  def authenticated_client(self) -> AuthenticatedClient:
    """Get the authenticated client"""
    return self._authenticated_client


def create_clients(auth_method: str, **kwargs) -> RoboSystemsClients:
  """Factory function to create extensions with proper authentication

  Args:
      auth_method: 'api_key', 'cookie', or 'token'
      **kwargs: Authentication parameters

  Returns:
      Configured extensions instance

  Examples:
      # API Key authentication
      ext = create_clients('api_key', api_key='your-key', base_url='https://api.robosystems.ai')

      # Cookie authentication
      ext = create_clients('cookie', cookies={'auth-token': 'token'})

      # JWT Token authentication
      ext = create_clients('token', token='jwt-token')
  """
  if auth_method == "api_key":
    api_key = kwargs.pop("api_key")
    return AuthenticatedClients(api_key, **kwargs)

  elif auth_method == "cookie":
    cookies = kwargs.pop("cookies")
    return CookieAuthClients(cookies, **kwargs)

  elif auth_method == "token":
    token = kwargs.pop("token")
    return TokenClients(token, **kwargs)

  else:
    raise ValueError(
      f"Unknown auth method: {auth_method}. Use 'api_key', 'cookie', or 'token'"
    )


# Example usage functions
def create_production_clients(api_key: str) -> AuthenticatedClients:
  """Create extensions for production environment"""
  return AuthenticatedClients(
    api_key=api_key,
    config=RoboSystemsClientConfig(
      base_url="https://api.robosystems.ai", max_retries=3, retry_delay=2000, timeout=60
    ),
  )


def create_development_clients(api_key: str) -> AuthenticatedClients:
  """Create extensions for development environment"""
  return AuthenticatedClients(
    api_key=api_key,
    config=RoboSystemsClientConfig(
      base_url="http://localhost:8000", max_retries=5, retry_delay=1000, timeout=30
    ),
  )
