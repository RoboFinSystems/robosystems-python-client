from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.dispose_check_request import DisposeCheckRequest
from ...models.error_response import ErrorResponse
from ...models.operation_envelope_dispose_check_response import (
  OperationEnvelopeDisposeCheckResponse,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
  graph_id: str,
  *,
  body: DisposeCheckRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> dict[str, Any]:
  headers: dict[str, Any] = {}
  if not isinstance(idempotency_key, Unset):
    headers["Idempotency-Key"] = idempotency_key

  _kwargs: dict[str, Any] = {
    "method": "post",
    "url": "/extensions/roboinvestor/{graph_id}/operations/dispose-check".format(
      graph_id=quote(str(graph_id), safe=""),
    ),
  }

  _kwargs["json"] = body.to_dict()

  headers["Content-Type"] = "application/json"

  _kwargs["headers"] = headers
  return _kwargs


def _parse_response(
  *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ErrorResponse | OperationEnvelopeDisposeCheckResponse | None:
  if response.status_code == 200:
    response_200 = OperationEnvelopeDisposeCheckResponse.from_dict(response.json())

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
) -> Response[ErrorResponse | OperationEnvelopeDisposeCheckResponse]:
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
  body: DisposeCheckRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeDisposeCheckResponse]:
  """Dispose Check

   Record a judgement on a total a received report states that does not foot: a category and a reason,
  with who and when. It changes no number and no result; the check still fails, and reads as looked
  at. A disposition is kept by company, total and calculation group, so loading the report again keeps
  it; when the difference is no longer the one it was judged on, it is returned as not holding.
  `supersedes` replaces an earlier disposition, or withdraws it when no new one is given; the earlier
  one stays in the company's register. `accept` records that the caller has read a standing
  disposition and accepts it, for one an AI operator drafted (`suggested_by`). With none of these, the
  call returns the report's failing checks and what stands on each.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (DisposeCheckRequest): CQRS body for `POST /operations/dispose-check`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeDisposeCheckResponse]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
    body=body,
    idempotency_key=idempotency_key,
  )

  response = client.get_httpx_client().request(
    **kwargs,
  )

  return _build_response(client=client, response=response)


def sync(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: DisposeCheckRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeDisposeCheckResponse | None:
  """Dispose Check

   Record a judgement on a total a received report states that does not foot: a category and a reason,
  with who and when. It changes no number and no result; the check still fails, and reads as looked
  at. A disposition is kept by company, total and calculation group, so loading the report again keeps
  it; when the difference is no longer the one it was judged on, it is returned as not holding.
  `supersedes` replaces an earlier disposition, or withdraws it when no new one is given; the earlier
  one stays in the company's register. `accept` records that the caller has read a standing
  disposition and accepts it, for one an AI operator drafted (`suggested_by`). With none of these, the
  call returns the report's failing checks and what stands on each.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (DisposeCheckRequest): CQRS body for `POST /operations/dispose-check`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeDisposeCheckResponse
  """

  return sync_detailed(
    graph_id=graph_id,
    client=client,
    body=body,
    idempotency_key=idempotency_key,
  ).parsed


async def asyncio_detailed(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: DisposeCheckRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> Response[ErrorResponse | OperationEnvelopeDisposeCheckResponse]:
  """Dispose Check

   Record a judgement on a total a received report states that does not foot: a category and a reason,
  with who and when. It changes no number and no result; the check still fails, and reads as looked
  at. A disposition is kept by company, total and calculation group, so loading the report again keeps
  it; when the difference is no longer the one it was judged on, it is returned as not holding.
  `supersedes` replaces an earlier disposition, or withdraws it when no new one is given; the earlier
  one stays in the company's register. `accept` records that the caller has read a standing
  disposition and accepts it, for one an AI operator drafted (`suggested_by`). With none of these, the
  call returns the report's failing checks and what stands on each.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (DisposeCheckRequest): CQRS body for `POST /operations/dispose-check`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      Response[ErrorResponse | OperationEnvelopeDisposeCheckResponse]
  """

  kwargs = _get_kwargs(
    graph_id=graph_id,
    body=body,
    idempotency_key=idempotency_key,
  )

  response = await client.get_async_httpx_client().request(**kwargs)

  return _build_response(client=client, response=response)


async def asyncio(
  graph_id: str,
  *,
  client: AuthenticatedClient,
  body: DisposeCheckRequest,
  idempotency_key: None | str | Unset = UNSET,
) -> ErrorResponse | OperationEnvelopeDisposeCheckResponse | None:
  """Dispose Check

   Record a judgement on a total a received report states that does not foot: a category and a reason,
  with who and when. It changes no number and no result; the check still fails, and reads as looked
  at. A disposition is kept by company, total and calculation group, so loading the report again keeps
  it; when the difference is no longer the one it was judged on, it is returned as not holding.
  `supersedes` replaces an earlier disposition, or withdraws it when no new one is given; the earlier
  one stays in the company's register. `accept` records that the caller has read a standing
  disposition and accepts it, for one an AI operator drafted (`suggested_by`). With none of these, the
  call returns the report's failing checks and what stands on each.

  **Idempotency**: supply an `Idempotency-Key` header to make safe retries; replays within 24 hours
  return the same envelope. Reusing the key with a different body returns HTTP 409 Conflict.

  Args:
      graph_id (str):
      idempotency_key (None | str | Unset):
      body (DisposeCheckRequest): CQRS body for `POST /operations/dispose-check`.

  Raises:
      errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
      httpx.TimeoutException: If the request takes longer than Client.timeout.

  Returns:
      ErrorResponse | OperationEnvelopeDisposeCheckResponse
  """

  return (
    await asyncio_detailed(
      graph_id=graph_id,
      client=client,
      body=body,
      idempotency_key=idempotency_key,
    )
  ).parsed
