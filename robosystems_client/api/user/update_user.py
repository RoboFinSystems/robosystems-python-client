from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_response import ErrorResponse
from ...models.update_user_request import UpdateUserRequest
from ...models.user_response import UserResponse
from ...types import Response


def _get_kwargs(
  *,
  body: UpdateUserRequest,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}

  _kwargs: dict[str, Any] = {
    "method": "put",
    "url": "/v1/user",
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | UserResponse | None:
  if response.status_code == 200:
    response_200 = UserResponse.from_dict(response.json())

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

  if response.status_code == 409:
    response_409 = ErrorResponse.from_dict(response.json())

    return response_409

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
) -> Response[ErrorResponse | UserResponse]:
  return Response(
    status_code=HTTPStatus(response.status_code),
    content=response.content,
    headers=response.headers,
    parsed=_parse_response(client=client, response=response),
  )


def sync_detailed(
  *,
  client: AuthenticatedClient,
  body: UpdateUserRequest,
) -> Response[ErrorResponse | UserResponse]:
  """Update User Profile

   Update the signed-in user's name or email address. Takes a signed-in session; an API key is answered
  with 401.

  Changing `email` needs a fresh proof in the same request (`reauth_password` or `reauth_assertion`)
  and does not take effect at once. The new address is returned as `pending_email` and a confirmation
  link is sent to it; `email` stays the current address, which keeps working for sign-in and password
  reset, until that link is opened while signed in to the account. A notice goes to the current
  address. A second request replaces the first, and its link stops working. On a deployment that runs
  without email verification the address changes at once and `pending_email` is not set.

  Args:
      body (UpdateUserRequest): Request model for updating user profile.

          Changing `email` re-authenticates: a fresh proof (password re-entry or a
          `mgmt`-flow passkey assertion) must accompany the request, exactly as
          passkey enrollment and removal require. Name-only updates need no proof.
          The new address takes effect once the link sent to it is confirmed.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | UserResponse]
  """

  kwargs = _get_kwargs(
    body=body,
  )

  response = client.get_httpx_client().request(
    **kwargs,
  )

  return _build_response(client=client, response=response)


def sync(
  *,
  client: AuthenticatedClient,
  body: UpdateUserRequest,
) -> ErrorResponse | UserResponse | None:
  """Update User Profile

   Update the signed-in user's name or email address. Takes a signed-in session; an API key is answered
  with 401.

  Changing `email` needs a fresh proof in the same request (`reauth_password` or `reauth_assertion`)
  and does not take effect at once. The new address is returned as `pending_email` and a confirmation
  link is sent to it; `email` stays the current address, which keeps working for sign-in and password
  reset, until that link is opened while signed in to the account. A notice goes to the current
  address. A second request replaces the first, and its link stops working. On a deployment that runs
  without email verification the address changes at once and `pending_email` is not set.

  Args:
      body (UpdateUserRequest): Request model for updating user profile.

          Changing `email` re-authenticates: a fresh proof (password re-entry or a
          `mgmt`-flow passkey assertion) must accompany the request, exactly as
          passkey enrollment and removal require. Name-only updates need no proof.
          The new address takes effect once the link sent to it is confirmed.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | UserResponse
  """

  return sync_detailed(
    client=client,
    body=body,
  ).parsed


async def asyncio_detailed(
  *,
  client: AuthenticatedClient,
  body: UpdateUserRequest,
) -> Response[ErrorResponse | UserResponse]:
  """Update User Profile

   Update the signed-in user's name or email address. Takes a signed-in session; an API key is answered
  with 401.

  Changing `email` needs a fresh proof in the same request (`reauth_password` or `reauth_assertion`)
  and does not take effect at once. The new address is returned as `pending_email` and a confirmation
  link is sent to it; `email` stays the current address, which keeps working for sign-in and password
  reset, until that link is opened while signed in to the account. A notice goes to the current
  address. A second request replaces the first, and its link stops working. On a deployment that runs
  without email verification the address changes at once and `pending_email` is not set.

  Args:
      body (UpdateUserRequest): Request model for updating user profile.

          Changing `email` re-authenticates: a fresh proof (password re-entry or a
          `mgmt`-flow passkey assertion) must accompany the request, exactly as
          passkey enrollment and removal require. Name-only updates need no proof.
          The new address takes effect once the link sent to it is confirmed.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | UserResponse]
  """

  kwargs = _get_kwargs(
    body=body,
  )

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  *,
  client: AuthenticatedClient,
  body: UpdateUserRequest,
) -> ErrorResponse | UserResponse | None:
  """Update User Profile

   Update the signed-in user's name or email address. Takes a signed-in session; an API key is answered
  with 401.

  Changing `email` needs a fresh proof in the same request (`reauth_password` or `reauth_assertion`)
  and does not take effect at once. The new address is returned as `pending_email` and a confirmation
  link is sent to it; `email` stays the current address, which keeps working for sign-in and password
  reset, until that link is opened while signed in to the account. A notice goes to the current
  address. A second request replaces the first, and its link stops working. On a deployment that runs
  without email verification the address changes at once and `pending_email` is not set.

  Args:
      body (UpdateUserRequest): Request model for updating user profile.

          Changing `email` re-authenticates: a fresh proof (password re-entry or a
          `mgmt`-flow passkey assertion) must accompany the request, exactly as
          passkey enrollment and removal require. Name-only updates need no proof.
          The new address takes effect once the link sent to it is confirmed.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | UserResponse
  """

  return (
    await asyncio_detailed(
      client=client,
      body=body,
    )
  ).parsed
