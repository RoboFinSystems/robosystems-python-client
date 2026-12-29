from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.auth_response import AuthResponse
from ...models.error_response import ErrorResponse
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/v1/auth/refresh",
  }

  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AuthResponse | ErrorResponse | None:
  if response.status_code == 200:
    response_200 = AuthResponse.from_dict(response.json())

    return response_200

  if response.status_code == 400:
    response_400 = ErrorResponse.from_dict(response.json())

    return response_400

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
) -> Response[AuthResponse | ErrorResponse]:
  return Response(
    status_code=HTTPStatus(response.status_code),
    content=response.content,
    headers=response.headers,
    parsed=_parse_response(client=client, response=response),
  )


def sync_detailed(
  *,
  client: AuthenticatedClient | Client,
) -> Response[AuthResponse | ErrorResponse]:
  """Refresh Session

   Revokes the current token and issues a new one. Accepts recently-expired tokens within the grace
  period. A session can be refreshed for 24 hours after sign-in; after that the user signs in again.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[AuthResponse | ErrorResponse]
  """

  kwargs = _get_kwargs()

  response = client.get_httpx_client().request(
    **kwargs,
  )

  return _build_response(client=client, response=response)


def sync(
  *,
  client: AuthenticatedClient | Client,
) -> AuthResponse | ErrorResponse | None:
  """Refresh Session

   Revokes the current token and issues a new one. Accepts recently-expired tokens within the grace
  period. A session can be refreshed for 24 hours after sign-in; after that the user signs in again.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      AuthResponse | ErrorResponse
  """

  return sync_detailed(
    client=client,
  ).parsed


async def asyncio_detailed(
  *,
  client: AuthenticatedClient | Client,
) -> Response[AuthResponse | ErrorResponse]:
  """Refresh Session

   Revokes the current token and issues a new one. Accepts recently-expired tokens within the grace
  period. A session can be refreshed for 24 hours after sign-in; after that the user signs in again.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[AuthResponse | ErrorResponse]
  """

  kwargs = _get_kwargs()

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  *,
  client: AuthenticatedClient | Client,
) -> AuthResponse | ErrorResponse | None:
  """Refresh Session

   Revokes the current token and issues a new one. Accepts recently-expired tokens within the grace
  period. A session can be refreshed for 24 hours after sign-in; after that the user signs in again.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      AuthResponse | ErrorResponse
  """

  return (
    await asyncio_detailed(
      client=client,
    )
  ).parsed
