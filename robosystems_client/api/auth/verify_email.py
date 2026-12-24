from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.auth_response import AuthResponse
from ...models.email_verification_request import EmailVerificationRequest
from ...models.error_response import ErrorResponse
from ...types import Response


def _get_kwargs(
  *,
  body: EmailVerificationRequest,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/v1/auth/email/verify",
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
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
  body: EmailVerificationRequest,
) -> Response[AuthResponse | ErrorResponse]:
  """Verify Email

   Verify an email address with the token from an email link, while signed in to the account. Without a
  session for that account it returns 403 and the token stays usable. Returns a renewed JWT.

  The link sent for a requested email change is confirmed here too: the account moves to the new
  address, verified, and a notice goes to the address it left. If another account has taken the
  address in the meantime it returns 409, the account keeps its address and the link stops working.

  Args:
      body (EmailVerificationRequest): Email verification request model.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[AuthResponse | ErrorResponse]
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
  client: AuthenticatedClient | Client,
  body: EmailVerificationRequest,
) -> AuthResponse | ErrorResponse | None:
  """Verify Email

   Verify an email address with the token from an email link, while signed in to the account. Without a
  session for that account it returns 403 and the token stays usable. Returns a renewed JWT.

  The link sent for a requested email change is confirmed here too: the account moves to the new
  address, verified, and a notice goes to the address it left. If another account has taken the
  address in the meantime it returns 409, the account keeps its address and the link stops working.

  Args:
      body (EmailVerificationRequest): Email verification request model.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      AuthResponse | ErrorResponse
  """

  return sync_detailed(
    client=client,
    body=body,
  ).parsed


async def asyncio_detailed(
  *,
  client: AuthenticatedClient | Client,
  body: EmailVerificationRequest,
) -> Response[AuthResponse | ErrorResponse]:
  """Verify Email

   Verify an email address with the token from an email link, while signed in to the account. Without a
  session for that account it returns 403 and the token stays usable. Returns a renewed JWT.

  The link sent for a requested email change is confirmed here too: the account moves to the new
  address, verified, and a notice goes to the address it left. If another account has taken the
  address in the meantime it returns 409, the account keeps its address and the link stops working.

  Args:
      body (EmailVerificationRequest): Email verification request model.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[AuthResponse | ErrorResponse]
  """

  kwargs = _get_kwargs(
    body=body,
  )

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  *,
  client: AuthenticatedClient | Client,
  body: EmailVerificationRequest,
) -> AuthResponse | ErrorResponse | None:
  """Verify Email

   Verify an email address with the token from an email link, while signed in to the account. Without a
  session for that account it returns 403 and the token stays usable. Returns a renewed JWT.

  The link sent for a requested email change is confirmed here too: the account moves to the new
  address, verified, and a notice goes to the address it left. If another account has taken the
  address in the meantime it returns 409, the account keeps its address and the link stops working.

  Args:
      body (EmailVerificationRequest): Email verification request model.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      AuthResponse | ErrorResponse
  """

  return (
    await asyncio_detailed(
      client=client,
      body=body,
    )
  ).parsed
