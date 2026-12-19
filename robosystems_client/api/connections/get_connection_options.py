from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.connection_options_response import ConnectionOptionsResponse
from ...models.error_response import ErrorResponse
from ...types import Response


def _get_kwargs(
  graph_id: str,
) -> dict[str, Any]:

  _kwargs: dict[str, Any] = {
    "method": "get",
    "url": "/v1/graphs/{graph_id}/connections/options".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ConnectionOptionsResponse | ErrorResponse | None:
  if response.status_code == 200:
    response_200 = ConnectionOptionsResponse.from_dict(response.json())

    return response_200

  if response.status_code == 400:
    response_400 = ErrorResponse.from_dict(response.json())

    return response_400

  if response.status_code == 401:
    response_401 = ErrorResponse.from_dict(response.json())

    return response_401

  if response.status_code == 403:
    response_403 = ErrorResponse.from_dict(response.json())

    return response_403

  if response.status_code == 404:
    response_404 = ErrorResponse.from_dict(response.json())

    return response_404

  if response.status_code == 422:
    response_422 = ErrorResponse.from_dict(response.json())

    return response_422

  if response.status_code == 429:
    response_429 = ErrorResponse.from_dict(response.json())

    return response_429

  if response.status_code == 500:
    response_500 = ErrorResponse.from_dict(response.json())

    return response_500

  if client.raise_on_unexpected_status:
    raise errors.UnexpectedStatus(response.status_code, response.content)
  else:
    return None


def _build_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[ConnectionOptionsResponse | ErrorResponse]:
  return Response(
    status_code=HTTPStatus(response.status_code),
    content=response.content,
    headers=response.headers,
    parsed=_parse_response(client=client, response=response),
  )


def sync_detailed(
  graph_id: str,
  *,
  client: AuthenticatedClient,
) -> Response[ConnectionOptionsResponse | ErrorResponse]:
  """List Connection Options

   Returns available providers and their requirements. Only enabled providers are included (gated by
  feature flags). QuickBooks requires OAuth 2.0; NetSuite signs in over OAuth 2.0 with PKCE; Mercury
  connects over OAuth 2.0, or with a personal API token (auth_type `api_key`) on a deployment with no
  Mercury OAuth client that allows tokens; Plaid authorizes through Plaid Link (auth_type `link`);
  external connections require no auth.

  Args:
      graph_id (str):

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ConnectionOptionsResponse | ErrorResponse]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
  )

  response = client.get_httpx_client().request(
    **kwargs,
  )

  return _build_response(client=client, response=response)


def sync(
  graph_id: str,
  *,
  client: AuthenticatedClient,
) -> ConnectionOptionsResponse | ErrorResponse | None:
  """List Connection Options

   Returns available providers and their requirements. Only enabled providers are included (gated by
  feature flags). QuickBooks requires OAuth 2.0; NetSuite signs in over OAuth 2.0 with PKCE; Mercury
  connects over OAuth 2.0, or with a personal API token (auth_type `api_key`) on a deployment with no
  Mercury OAuth client that allows tokens; Plaid authorizes through Plaid Link (auth_type `link`);
  external connections require no auth.

  Args:
      graph_id (str):

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ConnectionOptionsResponse | ErrorResponse
  """

  return sync_detailed(
    graph_id=graph_id,
    client=client,
  ).parsed


async def asyncio_detailed(
  graph_id: str,
  *,
  client: AuthenticatedClient,
) -> Response[ConnectionOptionsResponse | ErrorResponse]:
  """List Connection Options

   Returns available providers and their requirements. Only enabled providers are included (gated by
  feature flags). QuickBooks requires OAuth 2.0; NetSuite signs in over OAuth 2.0 with PKCE; Mercury
  connects over OAuth 2.0, or with a personal API token (auth_type `api_key`) on a deployment with no
  Mercury OAuth client that allows tokens; Plaid authorizes through Plaid Link (auth_type `link`);
  external connections require no auth.

  Args:
      graph_id (str):

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ConnectionOptionsResponse | ErrorResponse]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
  )

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  graph_id: str,
  *,
  client: AuthenticatedClient,
) -> ConnectionOptionsResponse | ErrorResponse | None:
  """List Connection Options

   Returns available providers and their requirements. Only enabled providers are included (gated by
  feature flags). QuickBooks requires OAuth 2.0; NetSuite signs in over OAuth 2.0 with PKCE; Mercury
  connects over OAuth 2.0, or with a personal API token (auth_type `api_key`) on a deployment with no
  Mercury OAuth client that allows tokens; Plaid authorizes through Plaid Link (auth_type `link`);
  external connections require no auth.

  Args:
      graph_id (str):

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ConnectionOptionsResponse | ErrorResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
    )
  ).parsed
